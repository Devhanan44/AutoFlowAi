import { ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'

export const useBookingsStore = defineStore('bookings', () => {
  const bookings = ref([])
  const loading = ref(false)
  const error = ref('')
  const { request } = useApiFetch()

  async function fetchBookings() {
    loading.value = true
    error.value = ''
    try {
      const result = await request('/bookings/')
      bookings.value = Array.isArray(result) ? result : []
      return bookings.value
    } catch (requestError) {
      error.value = requestError.message
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function updateBookingStatus(id, payload) {
    const updated = await request(`/bookings/${id}/status`, { method: 'PATCH', body: payload })
    bookings.value = bookings.value.map((booking) => (booking.id === id ? updated : booking))
    return updated
  }

  async function attachTollAndChallan(bookingId, payload) {
    const updated = await request(`/bookings/${bookingId}/toll-challan`, { method: 'POST', body: payload })
    bookings.value = bookings.value.map((booking) => booking.id === updated.id ? updated : booking)
    return updated
  }

  return { bookings, loading, error, fetchBookings, updateBookingStatus, attachTollAndChallan }
})
