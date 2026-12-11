import { ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'

export const useWorkshopPayrollStore = defineStore('workshopPayroll', () => {
  const parts = ref([])
  const deductions = ref([])
  const maintenanceLogs = ref([])
  const payrolls = ref([])
  const loading = ref(false)
  const error = ref('')
  const { request } = useApiFetch()

  async function fetchParts() {
    loading.value = true
    error.value = ''
    try {
      const result = await request('/workshop/parts')
      parts.value = Array.isArray(result) ? result : []
      return parts.value
    } catch (requestError) {
      error.value = requestError.message
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function createPart(payload) {
    const created = await request('/workshop/parts', { method: 'POST', body: payload })
    parts.value = [...parts.value, created]
    return created
  }

  async function restockPart(id, quantity) {
    const updated = await request(`/workshop/parts/${encodeURIComponent(id)}/restock`, {
      method: 'PATCH',
      query: { quantity },
    })
    parts.value = parts.value.map((part) => String(part.id) === String(id) ? updated : part)
    return updated
  }

  async function issuePart(id, quantity, reason = 'Manual stock issue') {
    const updated = await request(`/workshop/parts/${encodeURIComponent(id)}/issue`, {
      method: 'PATCH',
      query: { quantity, reason },
    })
    parts.value = parts.value.map((part) => String(part.id) === String(id) ? updated : part)
    return updated
  }

  async function fetchDeductions() {
    const result = await request('/workshop/deductions')
    deductions.value = Array.isArray(result) ? result : []
    return deductions.value
  }

  async function updatePart(id, payload) {
    const updated = await request(`/workshop/parts/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: payload,
    })
    parts.value = parts.value.map((part) => String(part.id) === String(id) ? updated : part)
    return updated
  }

  async function fetchMaintenanceLogs() {
    const result = await request('/workshop/maintenance-logs')
    maintenanceLogs.value = Array.isArray(result) ? result : []
    return maintenanceLogs.value
  }

  async function logMaintenance(payload) {
    const created = await request('/workshop/maintenance-logs', {
      method: 'POST',
      body: payload,
    })
    maintenanceLogs.value = [created, ...maintenanceLogs.value]
    return created
  }

  async function fetchPayrolls() {
    loading.value = true
    error.value = ''
    try {
      const result = await request('/payroll')
      payrolls.value = Array.isArray(result) ? result : []
      return payrolls.value
    } catch (requestError) {
      error.value = requestError.message
      throw requestError
    } finally {
      loading.value = false
    }
  }

  function generateSalarySlip(payload) {
    return request('/payroll/salary-slips', { method: 'POST', body: payload })
  }

  return {
    parts,
    deductions,
    maintenanceLogs,
    payrolls,
    loading,
    error,
    fetchParts,
    createPart,
    restockPart,
    issuePart,
    fetchDeductions,
    updatePart,
    fetchMaintenanceLogs,
    logMaintenance,
    fetchPayrolls,
    generateSalarySlip,
  }
})
