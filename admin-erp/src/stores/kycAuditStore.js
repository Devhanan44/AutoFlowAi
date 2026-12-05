import { ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'

export const useKycAuditStore = defineStore('kycAudit', () => {
  const kycQueue = ref([])
  const damageAudits = ref([])
  const loading = ref(false)
  const error = ref('')
  const { request } = useApiFetch()

  async function fetchKycQueue() {
    loading.value = true
    error.value = ''
    try {
      const result = await request('/kyc/queue')
      kycQueue.value = Array.isArray(result) ? result : []
      return kycQueue.value
    } catch (requestError) {
      error.value = requestError.message
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function toggleUserBlacklist(userId, payload) {
    const result = await request(`/auth/users/${userId}/blacklist`, {
      method: 'PATCH',
      body: payload,
    })
    kycQueue.value = kycQueue.value.map((record) =>
      record.user_id === userId ? { ...record, user: result } : record,
    )
    return result
  }

  async function runDamageAudit(bookingId, payload) {
    const result = await request(`/kyc/bookings/${bookingId}/damage-audit`, {
      method: 'POST',
      body: payload,
    })
    damageAudits.value = [result, ...damageAudits.value]
    return result
  }

  return {
    kycQueue,
    damageAudits,
    loading,
    error,
    fetchKycQueue,
    toggleUserBlacklist,
    runDamageAudit,
  }
})
