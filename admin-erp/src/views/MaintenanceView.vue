<script setup>
import { computed, onMounted, ref } from 'vue'
import MaintenanceDiagnosticsPanel from '@/components/maintenance/MaintenanceDiagnosticsPanel.vue'
import MaintenanceHeader from '@/components/maintenance/MaintenanceHeader.vue'
import MaintenanceKpiRow from '@/components/maintenance/MaintenanceKpiRow.vue'
import MaintenanceSidePanel from '@/components/maintenance/MaintenanceSidePanel.vue'
import MaintenanceTabs from '@/components/maintenance/MaintenanceTabs.vue'
import WorkOrderModal from '@/components/maintenance/WorkOrderModal.vue'
import WorkOrdersTable from '@/components/maintenance/WorkOrdersTable.vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useMaintenanceStore } from '@/stores/maintenanceStore'

const maintenance = useMaintenanceStore()
const { pushAlert } = useDynamicAlert()
const activeTab = ref('active')
const modalOpen = ref(false)
const selectedOrder = ref(null)
const initialStatus = ref('in_progress')

const tabCounts = computed(() => ({
  active: maintenance.orders.filter((order) =>
    ['scheduled', 'in_progress', 'awaiting_parts'].includes(order.status),
  ).length,
  scheduled: maintenance.orders.filter((order) => order.status === 'scheduled').length,
  history: maintenance.orders.filter((order) =>
    ['completed', 'cancelled'].includes(order.status),
  ).length,
  inspections: maintenance.inspections.length,
  triggers: maintenance.serviceDueVehicles.length,
}))

const tableOrders = computed(() => {
  if (activeTab.value === 'schedule') return maintenance.scheduledOrders
  if (activeTab.value === 'history') return maintenance.serviceHistory
  return maintenance.activeOrders
})

const tableTitle = computed(() => ({
  active: 'Active Work Orders',
  schedule: 'Preventative Maintenance Schedule',
  history: 'Completed & Cancelled Work Orders',
}[activeTab.value]))

onMounted(() => {
  maintenance.load().catch((error) => {
    pushAlert(error instanceof Error ? error.message : 'Maintenance data could not be loaded.', 'danger')
  })
})

function openCreate(status = 'in_progress') {
  selectedOrder.value = null
  initialStatus.value = status
  modalOpen.value = true
}

function openEdit(order) {
  selectedOrder.value = order
  modalOpen.value = true
}

function closeModal(open) {
  modalOpen.value = open
  if (!open) selectedOrder.value = null
}

async function handleSubmit(payload) {
  try {
    if (selectedOrder.value) {
      await maintenance.updateWorkOrder(selectedOrder.value.id, payload)
      pushAlert('Work order updated.', 'success')
    } else {
      await maintenance.createWorkOrder(payload)
      pushAlert('Work order created.', 'success')
    }
    closeModal(false)
  } catch (error) {
    pushAlert(error instanceof Error ? error.message : 'Work order could not be saved.', 'danger')
  }
}

async function completeWorkOrder(order) {
  try {
    await maintenance.updateWorkOrder(order.id, { status: 'completed' })
    pushAlert(`${order.work_order_code} marked completed. Record actual cost with Update if available.`, 'success')
  } catch (error) {
    pushAlert(error instanceof Error ? error.message : 'Work order could not be completed.', 'danger')
  }
}

async function deleteWorkOrder(order) {
  if (!window.confirm(`Delete ${order.work_order_code}? This cannot be undone.`)) return
  try {
    await maintenance.deleteWorkOrder(order.id)
    pushAlert(`${order.work_order_code} deleted.`, 'success')
  } catch (error) {
    pushAlert(error instanceof Error ? error.message : 'Work order could not be deleted.', 'danger')
  }
}

async function refresh() {
  try {
    await maintenance.load()
    pushAlert('Maintenance data refreshed.', 'success')
  } catch (error) {
    pushAlert(error instanceof Error ? error.message : 'Maintenance data could not be refreshed.', 'danger')
  }
}

function csvCell(value) {
  let text = String(value ?? '').replace(/[\r\n]+/g, ' ')
  if (/^[=+\-@]/.test(text)) text = `'${text}`
  return `"${text.replace(/"/g, '""')}"`
}

function exportSchedule() {
  const scheduled = maintenance.orders.filter((order) => order.status === 'scheduled')
  if (!scheduled.length) {
    pushAlert('There are no scheduled work orders to export.', 'warning')
    return
  }

  const rows = [
    ['Work Order', 'Vehicle', 'Plate', 'Category', 'Service Type', 'Priority', 'Mechanic', 'Scheduled At', 'Estimated Cost (PKR)'],
    ...scheduled.map((order) => [
      order.work_order_code,
      order.vehicle_name,
      order.vehicle_plate,
      order.category,
      order.service_type,
      order.priority,
      order.assigned_mechanic_name || 'Unassigned',
      order.scheduled_at || '',
      order.estimated_cost_pkr ?? '',
    ]),
  ]
  const csv = rows.map((row) => row.map(csvCell).join(',')).join('\r\n')
  const objectUrl = URL.createObjectURL(new Blob([`\uFEFF${csv}`], { type: 'text/csv;charset=utf-8' }))
  const link = document.createElement('a')
  link.href = objectUrl
  link.download = `maintenance-schedule-${new Date().toISOString().slice(0, 10)}.csv`
  link.click()
  URL.revokeObjectURL(objectUrl)
}

function resetFilters() {
  maintenance.search = ''
  maintenance.selectedCategory = ''
  maintenance.selectedStatus = ''
  maintenance.selectedPriority = ''
}
</script>

<template>
  <section class="grid gap-4">
    <MaintenanceHeader
      :loading="maintenance.loading"
      :loaded="maintenance.loaded"
      @create="openCreate()"
      @schedule="openCreate('scheduled')"
      @inspections="activeTab = 'inspections'"
      @export="exportSchedule"
      @refresh="refresh"
    />

    <p
      v-if="maintenance.error"
      class="rounded-lg border border-af-accent-danger/25 bg-af-accent-danger-soft px-4 py-3 text-sm text-status-danger"
      role="alert"
    >
      {{ maintenance.error }}
    </p>
    <p
      v-if="maintenance.loading && !maintenance.loaded"
      class="rounded-lg border border-af-border-subtle bg-af-bg-card px-4 py-6 text-center text-sm text-af-text-muted"
      role="status"
    >
      Loading work orders, fleet, mechanics, and inspections...
    </p>

    <template v-if="maintenance.loaded">
      <MaintenanceKpiRow :metrics="maintenance.kpis" />

      <MaintenanceTabs :active-tab="activeTab" :counts="tabCounts" @change="activeTab = $event" />

      <div
        v-if="['active', 'schedule'].includes(activeTab)"
        class="grid min-w-0 items-start gap-3 2xl:grid-cols-[minmax(0,1.7fr)_minmax(17rem,0.72fr)]"
      >
        <WorkOrdersTable
          :orders="tableOrders"
          :categories="maintenance.categories"
          :search="maintenance.search"
          :category="maintenance.selectedCategory"
          :status="maintenance.selectedStatus"
          :priority="maintenance.selectedPriority"
          :loading="maintenance.loading"
          :title="tableTitle"
          @update:search="maintenance.search = $event"
          @update:category="maintenance.selectedCategory = $event"
          @update:status="maintenance.selectedStatus = $event"
          @update:priority="maintenance.selectedPriority = $event"
          @clear-filters="resetFilters"
          @edit="openEdit"
          @complete="completeWorkOrder"
          @delete="deleteWorkOrder"
        />
        <MaintenanceSidePanel
          :overdue-orders="maintenance.overdueOrders"
          :upcoming-orders="maintenance.upcomingOrders"
          :mechanic-workload="maintenance.mechanicWorkload"
          :service-due-vehicles="maintenance.serviceDueVehicles"
        />
      </div>

      <WorkOrdersTable
        v-else-if="activeTab === 'history'"
        :orders="tableOrders"
        :categories="maintenance.categories"
        :search="maintenance.search"
        :category="maintenance.selectedCategory"
        :status="maintenance.selectedStatus"
        :priority="maintenance.selectedPriority"
        :loading="maintenance.loading"
        :title="tableTitle"
        @update:search="maintenance.search = $event"
        @update:category="maintenance.selectedCategory = $event"
        @update:status="maintenance.selectedStatus = $event"
        @update:priority="maintenance.selectedPriority = $event"
        @clear-filters="resetFilters"
        @edit="openEdit"
        @complete="completeWorkOrder"
        @delete="deleteWorkOrder"
      />

      <MaintenanceDiagnosticsPanel
        v-else
        :active-tab="activeTab"
        :inspections="maintenance.inspections"
        :vehicles="maintenance.vehicles"
        :service-due-vehicles="maintenance.serviceDueVehicles"
        :staff="maintenance.staff"
      />
    </template>

    <WorkOrderModal
      :open="modalOpen"
      :order="selectedOrder"
      :vehicles="maintenance.vehicles"
      :mechanics="maintenance.mechanics"
      :saving="maintenance.saving"
      :initial-status="initialStatus"
      @update:open="closeModal"
      @submit="handleSubmit"
    />
  </section>
</template>
