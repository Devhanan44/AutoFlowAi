import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useApiFetch } from '@/composables/useApiFetch'
import { useWebSocket } from '@/composables/useWebSocket'
import { useDashboardStore } from '@/stores/dashboardStore'
import { useGeofenceStore } from '@/stores/geofenceStore'

const REFRESH_INTERVAL_MS = 15000

function createWebSocketUrl() {
  const apiBase = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1').replace(/\/+$/, '')
  const configuredUrl = import.meta.env.VITE_GEOFENCE_WS_URL
  const endpoint = configuredUrl || `${apiBase}/geofence/ws`
  const url = new URL(endpoint, window.location.origin)
  if (!configuredUrl) url.protocol = url.protocol === 'https:' ? 'wss:' : 'ws:'
  const token = window.localStorage.getItem('access_token')
  if (token) url.searchParams.set('access_token', token)
  return url.toString()
}

function normalizedStatus(vehicle) {
  return String(vehicle.status || '').toLowerCase().replace(/[\s-]+/g, '_')
}

export function useLiveOperationsMap() {
  const dashboard = useDashboardStore()
  const geofence = useGeofenceStore()
  const { request } = useApiFetch()
  const { isConnected, lastMessage, error: socketError, connect } = useWebSocket(createWebSocketUrl())
  const selectedVehicleId = ref(null)
  const trackedVehicleId = ref(null)
  const activeFilter = ref('all')
  const listSearch = ref('')
  const error = ref('')
  const actionBusyId = ref(null)
  const savingZone = ref(false)
  let refreshTimer = null

  const vehicles = computed(() => geofence.liveVehicles.map((vehicle) => ({
    ...vehicle,
    hasAlert: geofence.alerts.some((alert) =>
      String(alert.vehicle_id) === String(vehicle.vehicle_id) && alert.status === 'open',
    ),
  })))
  const vehicleCounts = computed(() => ({
    all: vehicles.value.length,
    on_trip: vehicles.value.filter((vehicle) => normalizedStatus(vehicle) === 'on_trip').length,
    idle: vehicles.value.filter((vehicle) => ['available', 'idle', 'parked'].includes(normalizedStatus(vehicle))).length,
    maintenance: vehicles.value.filter((vehicle) => normalizedStatus(vehicle) === 'maintenance').length,
  }))
  const visibleVehicles = computed(() => {
    const queries = [dashboard.searchQuery, listSearch.value]
      .map((query) => query.trim().toLocaleLowerCase())
      .filter(Boolean)
    return vehicles.value.filter((vehicle) => {
      const status = normalizedStatus(vehicle)
      const statusMatches = activeFilter.value === 'all'
        || (activeFilter.value === 'idle' && ['available', 'idle', 'parked'].includes(status))
        || status === activeFilter.value
      const searchableValues = [
        vehicle.plate_number,
        vehicle.name,
        vehicle.model,
        vehicle.driver_name,
        vehicle.location,
        vehicle.route,
        vehicle.trip_id,
      ].map((value) => String(value ?? '').toLocaleLowerCase())
      const searchMatches = queries.every((query) =>
        searchableValues.some((value) => value.includes(query)),
      )
      return statusMatches && searchMatches
    })
  })
  const selectedVehicle = computed(() =>
    vehicles.value.find((vehicle) => String(vehicle.vehicle_id) === String(selectedVehicleId.value)) || null,
  )

  async function sync() {
    error.value = ''
    try {
      await geofence.fetchData()
    } catch (requestError) {
      error.value = requestError instanceof Error ? requestError.message : 'Live fleet data could not be refreshed.'
    }
  }

  async function createZone(payload) {
    savingZone.value = true
    error.value = ''
    try {
      await geofence.createZone(payload)
    } catch (requestError) {
      error.value = requestError instanceof Error ? requestError.message : 'Route or zone could not be created.'
      throw requestError
    } finally {
      savingZone.value = false
    }
  }

  async function toggleImmobilizer(vehicle) {
    const vehicleId = vehicle.vehicle_id
    actionBusyId.value = vehicleId
    error.value = ''
    try {
      const result = await request(`/geofence/vehicles/${encodeURIComponent(vehicleId)}/immobilizer`, {
        method: 'POST',
        body: {},
      })
      geofence.liveVehicles = geofence.liveVehicles.map((item) =>
        String(item.vehicle_id) === String(vehicleId)
          ? { ...item, immobilized: Boolean(result.immobilized) }
          : item,
      )
      return result
    } catch (requestError) {
      error.value = requestError instanceof Error ? requestError.message : 'Immobilizer state could not be changed.'
      throw requestError
    } finally {
      actionBusyId.value = null
    }
  }

  function selectVehicle(vehicle) {
    selectedVehicleId.value = vehicle ? vehicle.vehicle_id : null
  }

  function trackVehicle(vehicle) {
    selectedVehicleId.value = vehicle.vehicle_id
    trackedVehicleId.value = vehicle.vehicle_id
  }

  onMounted(() => {
    connect()
    sync()
    refreshTimer = window.setInterval(sync, REFRESH_INTERVAL_MS)
  })

  onBeforeUnmount(() => {
    window.clearInterval(refreshTimer)
  })

  watch(lastMessage, (message) => {
    if (!message) return
    if (message.type === 'telemetry_snapshot') geofence.ingestTelemetrySnapshot(message.vehicles)
    else if (message.vehicle_id !== undefined) geofence.ingestTelemetryPoint(message)
  })

  return {
    dashboard,
    geofence,
    isConnected,
    socketError,
    selectedVehicleId,
    trackedVehicleId,
    activeFilter,
    listSearch,
    error,
    actionBusyId,
    savingZone,
    vehicles,
    vehicleCounts,
    visibleVehicles,
    selectedVehicle,
    sync,
    createZone,
    toggleImmobilizer,
    selectVehicle,
    trackVehicle,
  }
}
