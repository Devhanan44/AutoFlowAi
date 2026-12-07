import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'

export const useGeofenceStore = defineStore('geofence', () => {
  const zones = ref([])
  const liveVehicles = ref([])
  const alerts = ref([])
  const loading = ref(false)
  const error = ref('')
  const lastUpdated = ref(null)
  const openAlertCount = computed(() => alerts.value.filter((alert) => alert.status !== 'acknowledged').length)
  const { request } = useApiFetch()

  async function fetchData() {
    loading.value = true
    error.value = ''
    try {
      const [zoneResult, alertResult, telemetryResult] = await Promise.all([
        request('/geofence/zones'),
        request('/geofence/alerts', { query: { limit: 30 } }),
        request('/geofence/telemetry'),
      ])
      zones.value = Array.isArray(zoneResult) ? zoneResult : []
      alerts.value = Array.isArray(alertResult) ? alertResult : []
      liveVehicles.value = Array.isArray(telemetryResult) ? telemetryResult : []
      lastUpdated.value = new Date()
      return { zones: zones.value, alerts: alerts.value, vehicles: liveVehicles.value }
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

  async function updateZone(zoneId, payload) {
    const updated = await request(`/geofence/zones/${encodeURIComponent(zoneId)}`, {
      method: 'PATCH',
      body: payload,
    })
    zones.value = zones.value.map((zone) => String(zone.id) === String(zoneId) ? updated : zone)
    return updated
  }

  async function acknowledgeAlert(alertId) {
    const updated = await request(`/geofence/alerts/${encodeURIComponent(alertId)}/acknowledge`, {
      method: 'PATCH',
    })
    alerts.value = alerts.value.map((alert) => String(alert.id) === String(alertId) ? updated : alert)
    return updated
  }

  async function inspectAlert(alertId) {
    return request(`/geofence/alerts/${encodeURIComponent(alertId)}`)
  }

  function ingestTelemetryPoint(point) {
    if (!point || point.vehicle_id === undefined) return
    const index = liveVehicles.value.findIndex((vehicle) => vehicle.vehicle_id === point.vehicle_id)
    if (index === -1) liveVehicles.value.push(point)
    else liveVehicles.value[index] = { ...liveVehicles.value[index], ...point }
    if (point.alert) alerts.value = [point.alert, ...alerts.value].slice(0, 100)
    lastUpdated.value = new Date()
  }

  function ingestTelemetrySnapshot(vehicles) {
    if (!Array.isArray(vehicles)) return
    liveVehicles.value = vehicles
    lastUpdated.value = new Date()
  }

  async function toggleImmobilizer(vehicleId) {
    const result = await request(`/geofence/vehicles/${encodeURIComponent(vehicleId)}/immobilizer`, {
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
    lastUpdated,
    openAlertCount,
    fetchData,
    createZone,
    updateZone,
    acknowledgeAlert,
    inspectAlert,
    ingestTelemetryPoint,
    ingestTelemetrySnapshot,
    toggleImmobilizer,
  }
})
