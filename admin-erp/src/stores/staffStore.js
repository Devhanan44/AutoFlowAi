import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { normalizeApiError, useApiFetch } from '@/composables/useApiFetch'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1').replace(/\/+$/, '')

export const useStaffStore = defineStore('staff', () => {
  const staff = ref([])
  const vehicles = ref([])
  const parts = ref([])
  const inspections = ref([])
  const maintenanceLogs = ref([])
  const payroll = ref([])
  const trips = ref([])
  const loading = ref(false)
  const error = ref('')
  const lastUpdated = ref(null)
  const { request } = useApiFetch()

  const kpis = computed(() => ({
    total: staff.value.length,
    onDuty: staff.value.filter((member) => ['on-duty', 'on-trip'].includes(member.status)).length,
    onLeave: staff.value.filter((member) => member.status === 'on-leave').length,
    inWorkshop: staff.value.filter((member) => member.status === 'in-workshop').length,
  }))

  async function fetchData() {
    loading.value = true
    error.value = ''
    try {
      const [staffRows, vehicleRows, partRows, payrollRows, inspectionRows, logRows, tripRows] = await Promise.all([
        request('/staff/', { query: { active: true, limit: 500 } }),
        request('/vehicles/fleet'),
        request('/workshop/parts'),
        request('/payroll/'),
        request('/staff/inspections', { query: { limit: 100 } }),
        request('/workshop/maintenance-logs'),
        request('/bookings/'),
      ])
      staff.value = Array.isArray(staffRows) ? staffRows : []
      vehicles.value = Array.isArray(vehicleRows) ? vehicleRows : []
      parts.value = Array.isArray(partRows) ? partRows : []
      payroll.value = Array.isArray(payrollRows) ? payrollRows : []
      inspections.value = Array.isArray(inspectionRows) ? inspectionRows : []
      maintenanceLogs.value = Array.isArray(logRows) ? logRows : []
      trips.value = Array.isArray(tripRows) ? tripRows : []
      lastUpdated.value = new Date()
      return staff.value
    } catch (requestError) {
      error.value = requestError instanceof Error ? requestError.message : 'Staff data could not be loaded.'
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function fetchStaff() {
    const result = await request('/staff/', { query: { active: true, limit: 500 } })
    staff.value = Array.isArray(result) ? result : []
    return staff.value
  }

  async function fetchVehicles() {
    const result = await request('/vehicles/fleet')
    vehicles.value = Array.isArray(result) ? result : []
    return vehicles.value
  }

  async function createStaff(payload) {
    const created = await request('/staff/', { method: 'POST', body: payload })
    staff.value = [...staff.value, created]
    return created
  }

  async function updateStaff(id, payload) {
    const updated = await request(`/staff/${encodeURIComponent(id)}`, { method: 'PATCH', body: payload })
    if (updated.active) {
      staff.value = staff.value.map((member) => String(member.id) === String(id) ? updated : member)
    } else {
      staff.value = staff.value.filter((member) => String(member.id) !== String(id))
    }
    return updated
  }

  async function updateDuty(id, payload) {
    const updated = await request(`/staff/${encodeURIComponent(id)}/duty`, { method: 'PATCH', body: payload })
    const previous = staff.value.find((member) => String(member.id) === String(id))
    if (previous?.trip_id && String(previous.trip_id) !== String(updated.trip_id)) {
      trips.value = trips.value.map((trip) => String(trip.id) === String(previous.trip_id) ? { ...trip, driver_id: null } : trip)
    }
    if (updated.trip_id) {
      trips.value = trips.value.map((trip) => String(trip.id) === String(updated.trip_id)
        ? { ...trip, driver_id: updated.id, status: updated.status === 'on-trip' ? 'on_trip' : trip.status }
        : trip)
    }
    staff.value = staff.value.map((member) => String(member.id) === String(id) ? updated : member)
    return updated
  }

  async function submitInspection(payload) {
    const created = await request('/staff/inspections', { method: 'POST', body: payload })
    inspections.value = [created, ...inspections.value]
    const member = staff.value.find((item) => String(item.id) === String(payload.staff_id))
    vehicles.value = vehicles.value.map((vehicle) => String(vehicle.id) === String(payload.vehicle_id)
      ? { ...vehicle, current_mileage: payload.odometer_km, status: payload.inspection_type === 'pickup' ? 'on_trip' : vehicle.status === 'maintenance' ? 'maintenance' : 'available' }
      : vehicle)
    staff.value = staff.value.map((item) => String(item.id) === String(payload.staff_id)
      ? {
          ...item,
          status: item.role_type !== 'driver' ? item.status : payload.inspection_type === 'pickup' ? 'on-trip' : 'on-duty',
          vehicle_id: payload.inspection_type === 'pickup' && item.role_type === 'driver' ? payload.vehicle_id : item.vehicle_id,
          trip_id: payload.inspection_type === 'return' && item.role_type === 'driver' ? null : item.trip_id,
        }
      : item)
    if (member?.trip_id) {
      trips.value = trips.value.map((trip) => String(trip.id) === String(member.trip_id)
        ? { ...trip, status: payload.inspection_type === 'pickup' ? 'on_trip' : 'completed', driver_id: member.id }
        : trip)
    }
    return created
  }

  async function submitMaintenance(payload) {
    const created = await request('/workshop/maintenance-logs', { method: 'POST', body: payload })
    maintenanceLogs.value = [created, ...maintenanceLogs.value]
    const usages = new Map()
    payload.parts_used.forEach(({ part_id, quantity }) => usages.set(part_id, (usages.get(part_id) || 0) + quantity))
    parts.value = parts.value.map((part) => ({ ...part, quantity: part.quantity - (usages.get(part.id) || 0) }))
    vehicles.value = vehicles.value.map((vehicle) => String(vehicle.id) === String(payload.vehicle_id)
      ? { ...vehicle, current_mileage: payload.mileage_km ?? vehicle.current_mileage, status: payload.maintenance_status === 'in_workshop' ? 'maintenance' : 'available' }
      : vehicle)
    staff.value = staff.value.map((member) => String(member.id) === String(payload.staff_id)
      ? { ...member, status: payload.maintenance_status === 'in_workshop' ? 'in-workshop' : 'on-duty' }
      : member)
    return created
  }

  async function createPart(payload) {
    const created = await request('/workshop/parts', { method: 'POST', body: payload })
    parts.value = [...parts.value, created]
    return created
  }

  async function generateSalarySlip(payload) {
    const result = await request('/payroll/salary-slips', { method: 'POST', body: payload })
    payroll.value = [
      result,
      ...payroll.value.filter((row) => !(String(row.employee_id) === String(result.employee_id) && row.month === result.month)),
    ]
    return result
  }

  async function downloadSalarySlip(path, filename = `salary-slip-${Date.now()}.pdf`) {
    const headers = new Headers()
    const token = window.localStorage.getItem('access_token')
    if (token) headers.set('Authorization', `Bearer ${token}`)
    const response = await fetch(new URL(`${API_BASE_URL}${path}`, window.location.origin), { headers })
    if (!response.ok) {
      const text = await response.text()
      let payload = null
      try {
        payload = text ? JSON.parse(text) : null
      } catch {
        payload = { detail: text }
      }
      throw new Error(normalizeApiError(payload, response.status))
    }
    const blob = await response.blob()
    const objectUrl = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = objectUrl
    link.download = filename
    link.click()
    window.setTimeout(() => URL.revokeObjectURL(objectUrl), 1000)
  }

  function ingestRoster(snapshot) {
    if (!Array.isArray(snapshot)) return
    staff.value = snapshot
    lastUpdated.value = new Date()
  }

  return {
    staff,
    vehicles,
    parts,
    inspections,
    maintenanceLogs,
    payroll,
    trips,
    loading,
    error,
    lastUpdated,
    kpis,
    fetchData,
    fetchStaff,
    fetchVehicles,
    createStaff,
    updateStaff,
    updateDuty,
    submitInspection,
    submitMaintenance,
    createPart,
    generateSalarySlip,
    downloadSalarySlip,
    ingestRoster,
  }
})
