import { computed, ref } from 'vue'
import { useApiFetch } from '@/composables/useApiFetch'

export function useComplianceHub() {
  const { request } = useApiFetch()
  const overview = ref(null)
  const alerts = ref([])
  const trainingRecords = ref([])
  const loading = ref(false)
  const syncing = ref(false)
  const actionError = ref('')
  const connectionError = ref('')
  const lastSyncedAt = ref(null)
  const hasData = computed(() => overview.value !== null)

  async function sync({ quiet = false } = {}) {
    if (quiet && (syncing.value || loading.value)) return
    if (quiet) syncing.value = true
    else loading.value = true
    actionError.value = ''
    try {
      overview.value = await request('/compliance/overview')
      lastSyncedAt.value = new Date()
      connectionError.value = ''
      return overview.value
    } catch (error) {
      connectionError.value = error instanceof Error ? error.message : 'Compliance data could not be refreshed.'
      actionError.value = connectionError.value
      return false
    } finally {
      loading.value = false
      syncing.value = false
    }
  }

  async function fetchAlerts(category) {
    actionError.value = ''
    try {
      const query = { status_filter: 'open' }
      if (category) query.category = category
      alerts.value = await request('/compliance/alerts', { query })
      return alerts.value
    } catch (error) {
      actionError.value = error instanceof Error ? error.message : 'Compliance alerts could not be loaded.'
      throw error
    }
  }

  async function resolveAlert(id) {
    actionError.value = ''
    try {
      await request(`/compliance/alerts/${encodeURIComponent(id)}/resolve`, { method: 'PATCH' })
      alerts.value = alerts.value.filter((alert) => alert.id !== id)
      await sync({ quiet: true })
      return true
    } catch (error) {
      actionError.value = error instanceof Error ? error.message : 'The alert could not be resolved.'
      return false
    }
  }

  async function createRenewal(payload) {
    actionError.value = ''
    try {
      await request('/compliance/renewals', { method: 'POST', body: payload })
      await sync({ quiet: true })
      return true
    } catch (error) {
      actionError.value = error instanceof Error ? error.message : 'The renewal could not be added.'
      return false
    }
  }

  async function scheduleRenewal(id, scheduledFor) {
    actionError.value = ''
    try {
      await request(`/compliance/renewals/${encodeURIComponent(id)}/schedule`, {
        method: 'PATCH',
        body: { scheduled_for: scheduledFor },
      })
      await sync({ quiet: true })
      return true
    } catch (error) {
      actionError.value = error instanceof Error ? error.message : 'The renewal could not be scheduled.'
      return false
    }
  }

  async function fetchTrainingRecords() {
    actionError.value = ''
    try {
      trainingRecords.value = await request('/compliance/trainings/records')
      return trainingRecords.value
    } catch (error) {
      actionError.value = error instanceof Error ? error.message : 'Training records could not be loaded.'
      throw error
    }
  }

  async function assignTraining(payload) {
    actionError.value = ''
    try {
      await request('/compliance/trainings/assign', { method: 'POST', body: payload })
    } catch (error) {
      actionError.value = error instanceof Error ? error.message : 'Training could not be assigned.'
      return false
    }
    const refreshed = await Promise.allSettled([sync({ quiet: true }), fetchTrainingRecords()])
    if (
      refreshed.some((result) => result.status === 'rejected')
      || (refreshed[0].status === 'fulfilled' && refreshed[0].value === false)
    ) {
      actionError.value = 'Training was assigned, but the latest records could not be refreshed.'
    }
    return true
  }

  async function completeTraining(id) {
    actionError.value = ''
    try {
      await request(`/compliance/trainings/records/${encodeURIComponent(id)}/complete`, { method: 'PATCH' })
    } catch (error) {
      actionError.value = error instanceof Error ? error.message : 'Training could not be marked complete.'
      return false
    }
    const refreshed = await Promise.allSettled([sync({ quiet: true }), fetchTrainingRecords()])
    if (
      refreshed.some((result) => result.status === 'rejected')
      || (refreshed[0].status === 'fulfilled' && refreshed[0].value === false)
    ) {
      actionError.value = 'Training was updated, but the latest records could not be refreshed.'
    }
    return true
  }

  async function recordAudit(notes) {
    actionError.value = ''
    try {
      await request('/compliance/audits', { method: 'POST', body: { notes } })
      await sync({ quiet: true })
      return true
    } catch (error) {
      actionError.value = error instanceof Error ? error.message : 'The audit could not be recorded.'
      return false
    }
  }

  return {
    overview,
    alerts,
    trainingRecords,
    loading,
    syncing,
    actionError,
    connectionError,
    lastSyncedAt,
    hasData,
    sync,
    fetchAlerts,
    resolveAlert,
    createRenewal,
    scheduleRenewal,
    fetchTrainingRecords,
    assignTraining,
    completeTraining,
    recordAudit,
  }
}
