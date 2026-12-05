import { ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'

export const useGeofenceStore = defineStore('geofence', () => {
  const zones = ref([])
  const liveVehicles = ref([])
  const alerts = ref([])
  const loading = ref(false)
  const error = ref('')
  const { request } = useApiFetch()

  async function fetchZones() {
    loading.value = true
    error.value = ''
    try {
      const result = await request('/geofence/zones')
      zones.value = Array.isArray(result) ? result : []
      return zones.value
    } catch (requestError) {
      error.value = requestError.message
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function createZone(payload) {
    const created = await request('/geofence/zones', { method: 'POST', body: payload })
    zones.value = [...zones.value, created]
    return created
  }

  function ingestTelemetryPoint(point) {
    if (!point || point.vehicle_id === undefined) return
    const index = liveVehicles.value.findIndex((vehicle) => vehicle.vehicle_id === point.vehicle_id)
    if (index === -1) liveVehicles.value.push(point)
    else liveVehicles.value[index] = { ...liveVehicles.value[index], ...point }
    if (point.alert) alerts.value = [point.alert, ...alerts.value].slice(0, 100)
  }

  async function toggleImmobilizer(vehicleId) {
    const result = await request(`/geofence/vehicles/${vehicleId}/immobilizer`, {
      method: 'POST',
      body: {},
    })
    return result
  }

  return {
    zones,
    liveVehicles,
    alerts,
    loading,
    error,
    fetchZones,
    createZone,
    ingestTelemetryPoint,
    toggleImmobilizer,
  }
})
