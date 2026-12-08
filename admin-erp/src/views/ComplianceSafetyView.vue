<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import ComplianceDialog from '@/components/compliance/ComplianceDialog.vue'
import CriticalViolationsCard from '@/components/compliance/CriticalViolationsCard.vue'
import FleetSafetyScoreCard from '@/components/compliance/FleetSafetyScoreCard.vue'
import RecordAuditModal from '@/components/compliance/RecordAuditModal.vue'
import RenewalDetailModal from '@/components/compliance/RenewalDetailModal.vue'
import RenewalScheduleModal from '@/components/compliance/RenewalScheduleModal.vue'
import TrainingAssignModal from '@/components/compliance/TrainingAssignModal.vue'
import TrainingCertificationsCard from '@/components/compliance/TrainingCertificationsCard.vue'
import TrainingRecordsModal from '@/components/compliance/TrainingRecordsModal.vue'
import UpcomingRenewalsCard from '@/components/compliance/UpcomingRenewalsCard.vue'
import ViolationDetailModal from '@/components/compliance/ViolationDetailModal.vue'
import { useComplianceHub } from '@/composables/useComplianceHub'

const hub = useComplianceHub()
const dialog = ref('')
const selectedRenewal = ref(null)
const alertLoading = ref(false)
const recordsLoading = ref(false)
const resolvingId = ref(null)
const completingId = ref(null)
const saving = ref(false)
const lastSyncedLabel = computed(() => {
  if (!hub.lastSyncedAt.value) return ''
  return hub.lastSyncedAt.value.toLocaleTimeString()
})
const activeAlerts = computed(() => {
  if (dialog.value !== 'alerts') return hub.alerts.value
  if (alertCategory.value === 'violation') {
    return hub.alerts.value.filter((alert) => ['violation', 'speeding'].includes(alert.category))
  }
  return hub.alerts.value
})
const alertCategory = ref('')
let pollTimer

async function loadOverview() {
  await hub.sync()
}

async function inspect(category) {
  if (category === 'pending_inspections' || category === 'driver_certification') {
    const targetCategory = category === 'pending_inspections' ? 'inspection' : 'driver_certification'
    selectedRenewal.value = hub.overview.value?.renewals.find(
      (renewal) => renewal.category === targetCategory
        && (category === 'driver_certification' ? renewal.status === 'overdue' : renewal.status !== 'completed'),
    ) ?? null
    dialog.value = 'renewal-detail'
    return
  }

  alertCategory.value = category
  alertLoading.value = true
  dialog.value = 'alerts'
  try {
    await hub.fetchAlerts(category === 'violation' ? undefined : category)
  } catch {
    // The composable exposes the error in the page-level alert.
  } finally {
    alertLoading.value = false
  }
}

function openRenewalSchedule(renewal) {
  selectedRenewal.value = renewal
  dialog.value = 'renewal-schedule'
}

function openRenewalDetails(renewal) {
  selectedRenewal.value = renewal
  dialog.value = 'renewal-detail'
}

async function saveRenewal(payload) {
  saving.value = true
  const saved = payload.id
    ? await hub.scheduleRenewal(payload.id, payload.scheduled_for)
    : await hub.createRenewal(payload)
  saving.value = false
  if (saved) dialog.value = ''
}

async function openTrainingRecords() {
  dialog.value = 'training-records'
  recordsLoading.value = true
  try {
    await hub.fetchTrainingRecords()
  } catch {
    // The composable exposes the error in the page-level alert.
  } finally {
    recordsLoading.value = false
  }
}

async function assignTraining(payload) {
  saving.value = true
  const assigned = await hub.assignTraining(payload)
  saving.value = false
  if (assigned) dialog.value = ''
}

async function resolveAlert(id) {
  resolvingId.value = id
  const resolved = await hub.resolveAlert(id)
  resolvingId.value = null
  if (resolved && !activeAlerts.value.length) dialog.value = ''
}

async function completeTraining(id) {
  completingId.value = id
  await hub.completeTraining(id)
  completingId.value = null
}

async function recordAudit(notes) {
  saving.value = true
  const recorded = await hub.recordAudit(notes)
  saving.value = false
  if (recorded) dialog.value = ''
}

function onVisibilityChange() {
  if (document.visibilityState === 'visible') hub.sync({ quiet: true })
}

onMounted(() => {
  loadOverview()
  pollTimer = window.setInterval(() => {
    if (document.visibilityState === 'visible') hub.sync({ quiet: true })
  }, 30000)
  document.addEventListener('visibilitychange', onVisibilityChange)
})

onBeforeUnmount(() => {
  window.clearInterval(pollTimer)
  document.removeEventListener('visibilitychange', onVisibilityChange)
})
</script>

<template>
  <div class="space-y-4">
    <header class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <div class="flex flex-wrap items-center gap-3">
        <h1 class="text-2xl font-bold tracking-tight text-af-text-primary sm:text-3xl">Compliance &amp; Safety Hub</h1>
        <span
          class="inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-medium"
          :class="hub.hasData.value && !hub.connectionError.value ? 'bg-af-accent-success-soft text-af-accent-success' : 'bg-af-accent-warning-soft text-af-accent-warning'"
        >
          <span class="h-2 w-2 rounded-full bg-current"></span>
          {{ hub.hasData.value ? (hub.connectionError.value ? 'Connection interrupted' : 'Live Fleet Data') : 'Connecting to fleet data' }}
        </span>
      </div>
      <div v-if="hub.actionError.value && dialog" class="fixed bottom-4 right-4 z-[60] max-w-lg rounded-lg border border-af-accent-danger/30 bg-af-bg-card px-4 py-3 text-sm text-af-accent-danger shadow-xl" role="alert">
        {{ hub.actionError.value }}
      </div>
      <div class="flex flex-wrap items-center justify-end gap-3">
        <span v-if="lastSyncedLabel" class="text-sm text-af-text-muted">Last synced · {{ lastSyncedLabel }}</span>
        <button
          type="button"
          class="inline-flex min-h-10 items-center justify-center gap-2 rounded-lg bg-af-accent-primary px-4 text-sm font-semibold text-af-text-inverse transition hover:opacity-90 disabled:cursor-wait disabled:opacity-70"
          :disabled="hub.loading.value || hub.syncing.value"
          @click="loadOverview"
        >
          <span aria-hidden="true">{{ hub.loading.value || hub.syncing.value ? '◌' : '↻' }}</span>
          {{ hub.loading.value || hub.syncing.value ? 'Syncing…' : 'Sync data' }}
        </button>
      </div>
    </header>

    <div v-if="hub.actionError.value" class="flex items-start justify-between gap-4 rounded-lg border border-af-accent-danger/30 bg-af-accent-danger-soft px-4 py-3 text-sm text-af-accent-danger" role="alert">
      <span>{{ hub.actionError.value }}</span>
      <button type="button" class="font-semibold underline" @click="hub.actionError.value = ''">Dismiss</button>
    </div>

    <section v-if="hub.loading.value && !hub.hasData.value" class="grid gap-5 lg:grid-cols-2" aria-label="Loading compliance data">
      <div v-for="index in 4" :key="index" class="h-[310px] animate-pulse rounded-xl border border-af-border-subtle bg-af-bg-card"></div>
    </section>

    <section v-else-if="hub.overview.value" class="grid items-start gap-5 lg:grid-cols-2">
      <FleetSafetyScoreCard :overview="hub.overview.value" @record-audit="dialog = 'audit'" />
      <CriticalViolationsCard :summary="hub.overview.value.alert_summary" @inspect="inspect" />
      <UpcomingRenewalsCard
        :renewals="hub.overview.value.renewals"
        @schedule="openRenewalSchedule"
        @view="openRenewalDetails"
        @add="dialog = 'renewal-create'"
      />
      <TrainingCertificationsCard
        :courses="hub.overview.value.training_courses"
        @view-records="openTrainingRecords"
        @assign="dialog = 'training-assign'"
      />
    </section>

    <div v-else-if="!hub.loading.value" class="rounded-xl border border-af-border-subtle bg-af-bg-card px-6 py-10 text-center shadow-sm">
      <h2 class="text-lg font-semibold text-af-text-primary">Compliance data is unavailable</h2>
      <p class="mt-2 text-sm text-af-text-secondary">The compliance service could not be reached. Check the API connection and try again.</p>
      <button type="button" class="mt-4 rounded-lg bg-af-accent-primary px-4 py-2 text-sm font-semibold text-af-text-inverse" @click="loadOverview">Retry connection</button>
    </div>

    <ViolationDetailModal
      :open="dialog === 'alerts'"
      :alerts="activeAlerts"
      :loading="alertLoading"
      :resolving-id="resolvingId"
      @close="dialog = ''"
      @resolve="resolveAlert"
    />
    <RenewalScheduleModal
      :open="dialog === 'renewal-schedule' || dialog === 'renewal-create'"
      :renewal="dialog === 'renewal-schedule' ? selectedRenewal : null"
      :saving="saving"
      @close="dialog = ''"
      @save="saveRenewal"
    />
    <RenewalDetailModal
      :open="dialog === 'renewal-detail' && !!selectedRenewal"
      :renewal="selectedRenewal"
      @close="dialog = ''"
      @schedule="openRenewalSchedule"
    />
    <TrainingAssignModal
      :open="dialog === 'training-assign'"
      :courses="hub.overview.value?.training_courses ?? []"
      :saving="saving"
      @close="dialog = ''"
      @assign="assignTraining"
    />
    <TrainingRecordsModal
      :open="dialog === 'training-records'"
      :records="hub.trainingRecords.value"
      :loading="recordsLoading"
      :completing-id="completingId"
      @close="dialog = ''"
      @complete="completeTraining"
    />
    <RecordAuditModal
      :open="dialog === 'audit'"
      :saving="saving"
      @close="dialog = ''"
      @save="recordAudit"
    />
    <ComplianceDialog
      :open="dialog === 'renewal-detail' && !selectedRenewal"
      title="No matching renewal"
      @close="dialog = ''"
    >
      <p class="text-sm text-af-text-secondary">There are no open renewal records in this category.</p>
    </ComplianceDialog>
  </div>
</template>
