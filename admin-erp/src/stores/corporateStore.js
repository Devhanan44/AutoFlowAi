import { ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'

export const useCorporateStore = defineStore('corporate', () => {
  const contracts = ref([])
  const myContract = ref(null)
  const loading = ref(false)
  const error = ref('')
  const { request } = useApiFetch()

  async function fetchContracts() {
    loading.value = true
    error.value = ''
    try {
      const result = await request('/corporate/contracts')
      contracts.value = Array.isArray(result) ? result : []
      return contracts.value
    } catch (requestError) {
      error.value = requestError.message
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function createContract(payload) {
    const created = await request('/corporate/contracts', { method: 'POST', body: payload })
    contracts.value = [...contracts.value, created]
    return created
  }

  async function fetchMyContract() {
    myContract.value = await request('/corporate/my-contract')
    return myContract.value
  }

  return { contracts, myContract, loading, error, fetchContracts, createContract, fetchMyContract }
})
