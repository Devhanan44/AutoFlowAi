import { ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'

export const useDashboardStore = defineStore('dashboard', () => {
  const vehicleCount = ref(0)
  const availableCount = ref(0)
  const activeTrips = ref(0)
  const surgeActive = ref(false)
  const recentAlerts = ref([])
  const errors = ref([])
  const loading = ref(false)
  const { request } = useApiFetch()

  async function fetchDashboard() {
    loading.value = true
    errors.value = []
    try {
      const [vehicleResult, bookingResult, alertResult] = await Promise.allSettled([
        request('/vehicles/'),
        request('/bookings/'),
        request('/geofence/alerts?limit=5'),
      ])
      if (vehicleResult.status === 'fulfilled') {
        const vehicles = Array.isArray(vehicleResult.value) ? vehicleResult.value : []
        vehicleCount.value = vehicles.length
        availableCount.value = vehicles.filter((vehicle) => vehicle.status === 'available').length
        const onTripCount = vehicles.filter((vehicle) => vehicle.status === 'on_trip').length
        surgeActive.value = vehicles.length > 0 && onTripCount / vehicles.length >= 0.85
      } else {
        errors.value.push(`Fleet: ${vehicleResult.reason.message}`)
      }
      if (bookingResult.status === 'fulfilled') {
        const bookings = Array.isArray(bookingResult.value) ? bookingResult.value : []
        activeTrips.value = bookings.filter((booking) => booking.status === 'on_trip').length
      } else {
        errors.value.push(`Bookings: ${bookingResult.reason.message}`)
      }
      if (alertResult.status === 'fulfilled') {
        recentAlerts.value = Array.isArray(alertResult.value) ? alertResult.value : []
      } else {
        errors.value.push(`Security alerts: ${alertResult.reason.message}`)
      }
    } finally {
      loading.value = false
    }
  }

  return {
    vehicleCount,
    availableCount,
    activeTrips,
    surgeActive,
    recentAlerts,
    errors,
    loading,
    fetchDashboard,
  }
})
