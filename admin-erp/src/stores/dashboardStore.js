import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'

export const useDashboardStore = defineStore('dashboard', () => {
  const vehicleCount = ref(0)
  const liveVehicles = ref([])
  const bookings = ref([])
  const recentAlerts = ref([])
  const errors = ref([])
  const loading = ref(false)
  const lastSynced = ref(null)
  const gpsConnected = ref(false)
  const navigationItems = ref([
    { label: 'Dashboard', route: 'dashboard', icon: 'grid' },
    { label: 'Fleet & Assets', route: 'dashboard', icon: 'fleet' },
    { label: 'Live Operations Map', route: 'dashboard', icon: 'map' },
    { label: 'Geofencing & Alerts', route: 'dashboard', icon: 'shield' },
    { label: 'Compliance & Safety', route: 'dashboard', icon: 'check' },
    { label: 'Reports & Analytics', route: 'dashboard', icon: 'chart' },
    { label: 'Fuel & Efficiency', route: 'dashboard', icon: 'fuel' },
    { label: 'Maintenance', route: 'dashboard', icon: 'tool' },
    { label: 'Users & Access', route: 'dashboard', icon: 'users' },
    { label: 'Settings', route: 'dashboard', icon: 'settings' },
  ])
  const profile = ref({ name: null, role: null, initials: null })
  const searchQuery = ref('')
  const { request } = useApiFetch()

  const onTripCount = computed(() =>
    liveVehicles.value.filter((vehicle) =>
      /trip|moving|active|route|in_progress/i.test(String(vehicle.status)),
    ).length,
  )
  const availableCount = computed(() =>
    liveVehicles.value.filter((vehicle) => String(vehicle.status).toLowerCase() === 'available').length,
  )
  const kpiCards = computed(() => [
    { label: 'Total fleet', value: vehicleCount.value, description: 'Vehicles in your fleet', icon: 'fleet', tone: 'blue' },
    { label: 'Active vehicles', value: onTripCount.value, description: 'Moving or currently on a trip', icon: 'active', tone: 'green' },
    { label: 'Open exceptions', value: recentAlerts.value.length, description: 'Alerts requiring attention', icon: 'alert', tone: 'red' },
    {
      label: 'Fleet utilization',
      value: vehicleCount.value
        ? `${Math.min(100, Math.round((liveVehicles.value.length / vehicleCount.value) * 100))}%`
        : '—',
      description: 'Vehicles reporting live positions',
      icon: 'delivery',
      tone: 'violet',
    },
  ])

  function dashboardBookings(nextBookings) {
    bookings.value = nextBookings
  }

  function syncStats() {
    return fetchDashboard()
  }

  async function fetchDashboard() {
    loading.value = true
    errors.value = []
    try {
      const [vehicleResult, bookingResult, alertResult, telemetryResult] = await Promise.allSettled([
        request('/vehicles/'),
        request('/bookings/'),
        request('/geofence/alerts?limit=5'),
        request('/geofence/telemetry'),
      ])
      if (vehicleResult.status === 'fulfilled') {
        const vehicles = Array.isArray(vehicleResult.value) ? vehicleResult.value : []
        vehicleCount.value = vehicles.length
        liveVehicles.value = vehicles
      } else {
        errors.value.push(`Fleet: ${vehicleResult.reason.message}`)
      }
      if (bookingResult.status === 'fulfilled') {
        const bookings = Array.isArray(bookingResult.value) ? bookingResult.value : []
        dashboardBookings(bookings)
      } else {
        errors.value.push(`Bookings: ${bookingResult.reason.message}`)
      }
      if (alertResult.status === 'fulfilled') {
        recentAlerts.value = Array.isArray(alertResult.value) ? alertResult.value : []
      } else {
        errors.value.push(`Security alerts: ${alertResult.reason.message}`)
      }
      if (telemetryResult.status === 'fulfilled') {
        const telemetry = Array.isArray(telemetryResult.value) ? telemetryResult.value : []
        liveVehicles.value = telemetry.length ? telemetry : liveVehicles.value
        gpsConnected.value = true
      }
      lastSynced.value = new Date()
    } finally {
      loading.value = false
    }

  }

  return {
    vehicleCount,
    availableCount,
    onTripCount,
    liveVehicles,
    bookings,
    recentAlerts,
    errors,
    loading,
    lastSynced,
    gpsConnected,
    navigationItems,
    profile,
    searchQuery,
    kpiCards,
    fetchDashboard,
    syncStats,
    dashboardBookings,
  }
})
