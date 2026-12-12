import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { maintenanceService } from '@/services/maintenanceService'

const ACTIVE_STATUSES = new Set(['scheduled', 'in_progress', 'awaiting_parts'])
const CLOSED_STATUSES = new Set(['completed', 'cancelled'])

function isWithinCurrentMonth(value) {
  if (!value) return false
  const date = new Date(value)
  const now = new Date()
  return date.getFullYear() === now.getFullYear() && date.getMonth() === now.getMonth()
}

function isWithinNextDays(value, days) {
  if (!value) return false
  const date = new Date(value)
  const now = new Date()
  const limit = new Date(now)
  limit.setDate(limit.getDate() + days)
  return date >= now && date <= limit
}

export const useMaintenanceStore = defineStore('maintenance', () => {
  const orders = ref([])
  const vehicles = ref([])
  const staff = ref([])
  const mechanics = ref([])
  const inspections = ref([])
  const loading = ref(false)
  const saving = ref(false)
  const loaded = ref(false)
  const error = ref('')
  const search = ref('')
  const selectedCategory = ref('')
  const selectedStatus = ref('')
  const selectedPriority = ref('')

  const categories = computed(() => [
    ...new Set(orders.value.map((order) => order.category).filter(Boolean)),
  ].sort())

  const filteredOrders = computed(() => {
    const term = search.value.trim().toLowerCase()
    return orders.value.filter((order) => {
      const matchesSearch =
        !term ||
        [
          order.work_order_code,
          order.vehicle_name,
          order.vehicle_plate,
          order.service_type,
          order.description,
          order.assigned_mechanic_name,
        ]
          .filter(Boolean)
          .join(' ')
          .toLowerCase()
          .includes(term)
      const matchesCategory = !selectedCategory.value || order.category === selectedCategory.value
      const matchesStatus = !selectedStatus.value || order.status === selectedStatus.value
      const matchesPriority = !selectedPriority.value || order.priority === selectedPriority.value
      return matchesSearch && matchesCategory && matchesStatus && matchesPriority
    })
  })

  const activeOrders = computed(() =>
    filteredOrders.value.filter((order) => ACTIVE_STATUSES.has(order.status)),
  )

  const scheduledOrders = computed(() =>
    filteredOrders.value
      .filter((order) => order.status === 'scheduled')
      .sort((a, b) => String(a.scheduled_at || '').localeCompare(String(b.scheduled_at || ''))),
  )

  const serviceHistory = computed(() =>
    filteredOrders.value.filter((order) => CLOSED_STATUSES.has(order.status)),
  )

  const overdueOrders = computed(() =>
    orders.value.filter(
      (order) => ACTIVE_STATUSES.has(order.status) && order.scheduled_at && new Date(order.scheduled_at) < new Date(),
    ),
  )

  const upcomingOrders = computed(() =>
    orders.value
      .filter((order) => order.status === 'scheduled' && isWithinNextDays(order.scheduled_at, 7))
      .sort((a, b) => String(a.scheduled_at).localeCompare(String(b.scheduled_at)))
      .slice(0, 5),
  )

  const serviceDueVehicles = computed(() => {
    const dueLimit = new Date()
    dueLimit.setDate(dueLimit.getDate() + 30)
    return vehicles.value
      .filter((vehicle) => vehicle.next_service_due && new Date(vehicle.next_service_due) <= dueLimit)
      .sort((a, b) => String(a.next_service_due).localeCompare(String(b.next_service_due)))
  })

  const mechanicWorkload = computed(() =>
    mechanics.value
      .filter((mechanic) => ['mechanic', 'workshop'].includes(mechanic.role_type))
      .map((mechanic) => ({
        ...mechanic,
        activeOrderCount: orders.value.filter(
          (order) =>
            order.assigned_mechanic_id === mechanic.id && ACTIVE_STATUSES.has(order.status),
        ).length,
      }))
      .sort((a, b) => b.activeOrderCount - a.activeOrderCount),
  )

  const kpis = computed(() => {
    const active = orders.value.filter((order) =>
      ['in_progress', 'awaiting_parts'].includes(order.status),
    )
    const waitingForParts = active.filter((order) => order.status === 'awaiting_parts').length
    const completedThisMonth = orders.value.filter(
      (order) => order.status === 'completed' && isWithinCurrentMonth(order.completed_at),
    )
    const actualCostRecords = completedThisMonth.filter((order) => order.actual_cost_pkr != null)
    const actualCost = actualCostRecords.reduce(
      (sum, order) => sum + Number(order.actual_cost_pkr),
      0,
    )

    return {
      activeCount: active.length,
      inProgressCount: active.length - waitingForParts,
      waitingForParts,
      scheduledNextWeekCount: orders.value.filter(
        (order) => order.status === 'scheduled' && isWithinNextDays(order.scheduled_at, 7),
      ).length,
      overdueCount: overdueOrders.value.length,
      completedThisMonthCount: completedThisMonth.length,
      actualCostMtd: actualCostRecords.length ? actualCost : null,
      actualCostRecordCount: actualCostRecords.length,
      vehiclesInMaintenance: new Set(active.map((order) => order.vehicle_id)).size,
    }
  })

  async function load() {
    loading.value = true
    error.value = ''
    try {
      const [orderRows, vehicleRows, mechanicRows, inspectionRows] = await Promise.all([
        maintenanceService.getWorkOrders(),
        maintenanceService.getVehicles(),
        maintenanceService.getMechanics(),
        maintenanceService.getInspections(),
      ])
      if (![orderRows, vehicleRows, mechanicRows, inspectionRows].every(Array.isArray)) {
        throw new Error('Maintenance data response was not in the expected format.')
      }
      orders.value = orderRows
      vehicles.value = vehicleRows
      staff.value = mechanicRows
      mechanics.value = mechanicRows.filter((member) =>
        ['mechanic', 'workshop'].includes(member.role_type),
      )
      inspections.value = inspectionRows
      loaded.value = true
      return orderRows
    } catch (requestError) {
      orders.value = []
      vehicles.value = []
      staff.value = []
      mechanics.value = []
      inspections.value = []
      loaded.value = false
      error.value =
        requestError instanceof Error ? requestError.message : 'Maintenance data could not be loaded.'
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function createWorkOrder(payload) {
    saving.value = true
    error.value = ''
    try {
      const created = await maintenanceService.createWorkOrder(payload)
      orders.value = [created, ...orders.value]
      return created
    } catch (requestError) {
      error.value =
        requestError instanceof Error ? requestError.message : 'Work order could not be created.'
      throw requestError
    } finally {
      saving.value = false
    }
  }

  async function updateWorkOrder(id, payload) {
    saving.value = true
    error.value = ''
    try {
      const updated = await maintenanceService.updateWorkOrder(id, payload)
      orders.value = orders.value.map((order) => (order.id === id ? updated : order))
      return updated
    } catch (requestError) {
      error.value =
        requestError instanceof Error ? requestError.message : 'Work order could not be updated.'
      throw requestError
    } finally {
      saving.value = false
    }
  }

  async function deleteWorkOrder(id) {
    saving.value = true
    error.value = ''
    try {
      await maintenanceService.deleteWorkOrder(id)
      orders.value = orders.value.filter((order) => order.id !== id)
    } catch (requestError) {
      error.value =
        requestError instanceof Error ? requestError.message : 'Work order could not be deleted.'
      throw requestError
    } finally {
      saving.value = false
    }
  }

  return {
    orders,
    vehicles,
    staff,
    mechanics,
    inspections,
    loading,
    saving,
    loaded,
    error,
    search,
    selectedCategory,
    selectedStatus,
    selectedPriority,
    categories,
    filteredOrders,
    activeOrders,
    scheduledOrders,
    serviceHistory,
    overdueOrders,
    upcomingOrders,
    serviceDueVehicles,
    mechanicWorkload,
    kpis,
    load,
    createWorkOrder,
    updateWorkOrder,
    deleteWorkOrder,
  }
})
