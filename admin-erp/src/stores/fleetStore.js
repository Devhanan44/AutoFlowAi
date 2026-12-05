import { ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'

export const useFleetStore = defineStore('fleet', () => {
  const vehicles = ref([])
  const filters = ref({ search: '', status: '', category: '' })
  const loading = ref(false)
  const error = ref('')
  const { request } = useApiFetch()

  async function fetchVehicles() {
    loading.value = true
    error.value = ''
    try {
      const result = await request('/vehicles/')
      vehicles.value = Array.isArray(result) ? result : []
      return vehicles.value
    } catch (requestError) {
      error.value = requestError.message
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function createVehicle(payload) {
    const created = await request('/vehicles/', { method: 'POST', body: payload })
    vehicles.value = [...vehicles.value, created]
    return created
  }

  async function updateVehicle(id, payload) {
    const updated = await request(`/vehicles/${id}`, { method: 'PATCH', body: payload })
    vehicles.value = vehicles.value.map((vehicle) => (vehicle.id === id ? updated : vehicle))
    return updated
  }

  return { vehicles, filters, loading, error, fetchVehicles, createVehicle, updateVehicle }
})
