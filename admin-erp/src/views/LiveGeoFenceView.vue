<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useWebSocket } from '@/composables/useWebSocket'
import { useGeofenceStore } from '@/stores/geofenceStore'
import ActiveGeofencesTable from '@/components/geofence/ActiveGeofencesTable.vue'
import AlertInspectModal from '@/components/geofence/AlertInspectModal.vue'
import GeofenceEditorModal from '@/components/geofence/GeofenceEditorModal.vue'
import GeofencePageHeader from '@/components/geofence/GeofencePageHeader.vue'
import LiveAlertsFeed from '@/components/geofence/LiveAlertsFeed.vue'
import LiveFleetMap from '@/components/geofence/LiveFleetMap.vue'

const geofence = useGeofenceStore()
const { pushAlert } = useDynamicAlert()
const { isConnected, lastMessage, error: socketError, connect } = useWebSocket(createWebSocketUrl())
const editorOpen = ref(false)
const editingZone = ref(null)
const savingZone = ref(false)
const busyZoneId = ref(null)
const busyAlertId = ref(null)
const actionError = ref('')
const inspectOpen = ref(false)
const inspectLoading = ref(false)
const inspectError = ref('')
const inspectedAlert = ref(null)
let refreshTimer = null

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

async function syncData() {
  actionError.value = ''
  try {
    await geofence.fetchData()
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Geofence data could not be refreshed.'
  }
}

onMounted(() => {
  connect()
  syncData()
  refreshTimer = window.setInterval(syncData, 15000)
})

onBeforeUnmount(() => {
  window.clearInterval(refreshTimer)
})

watch(lastMessage, (message) => {
  if (!message) return
  if (message.type === 'telemetry_snapshot') geofence.ingestTelemetrySnapshot(message.vehicles)
  else geofence.ingestTelemetryPoint(message)
  if (message.alert) {
    pushAlert(message.alert.message || message.alert.type || 'Geofence alert received', 'warning')
  }
})

function openCreate() {
  editingZone.value = null
  editorOpen.value = true
}

function openEdit(zone) {
  editingZone.value = zone
  editorOpen.value = true
}

async function saveZone(payload) {
  savingZone.value = true
  actionError.value = ''
  try {
    if (editingZone.value) await geofence.updateZone(editingZone.value.id, payload)
    else await geofence.createZone(payload)
    editorOpen.value = false
    pushAlert(editingZone.value ? 'Geofence settings saved.' : 'Geofence created.', 'success')
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Geofence could not be saved.'
  } finally {
    savingZone.value = false
  }
}

async function toggleZone(zone) {
  busyZoneId.value = zone.id
  actionError.value = ''
  try {
    await geofence.updateZone(zone.id, { active: !zone.active })
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Geofence status could not be updated.'
  } finally {
    busyZoneId.value = null
  }
}

async function acknowledgeAlert(alert) {
  busyAlertId.value = alert.id
  actionError.value = ''
  try {
    await geofence.acknowledgeAlert(alert.id)
    pushAlert('Alert acknowledged.', 'success')
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Alert could not be acknowledged.'
  } finally {
    busyAlertId.value = null
  }
}

async function inspectAlert(alert) {
  inspectedAlert.value = alert
  inspectOpen.value = true
  inspectLoading.value = true
  inspectError.value = ''
  try {
    inspectedAlert.value = await geofence.inspectAlert(alert.id)
  } catch (error) {
    inspectError.value = error instanceof Error ? error.message : 'Alert details could not be loaded.'
  } finally {
    inspectLoading.value = false
  }
}
</script>

<template>
  <section class="grid gap-4">
    <GeofencePageHeader
      :last-updated="geofence.lastUpdated"
      :loading="geofence.loading"
      :connected="isConnected"
      @sync="syncData"
      @create="openCreate"
    />

    <p v-if="geofence.error || actionError || socketError" class="rounded-lg border border-af-accent-warning/30 bg-af-accent-warning-soft px-4 py-3 text-sm text-af-text-primary" role="alert">
      {{ actionError || geofence.error || socketError }}
    </p>

    <div class="grid items-start gap-4 xl:grid-cols-[minmax(0,1.8fr)_minmax(300px,0.82fr)]">
      <LiveFleetMap :vehicles="geofence.liveVehicles" :zones="geofence.zones" />
      <LiveAlertsFeed
        :alerts="geofence.alerts"
        :loading="geofence.loading"
        :busy-alert-id="busyAlertId"
        @acknowledge="acknowledgeAlert"
        @inspect="inspectAlert"
      />
    </div>

    <ActiveGeofencesTable
      :zones="geofence.zones"
      :alerts="geofence.alerts"
      :loading="geofence.loading"
      :busy-zone-id="busyZoneId"
      @edit="openEdit"
      @toggle="toggleZone"
    />

    <GeofenceEditorModal
      :open="editorOpen"
      :zone="editingZone"
      :saving="savingZone"
      @close="editorOpen = false"
      @save="saveZone"
    />
    <AlertInspectModal
      :open="inspectOpen"
      :alert="inspectedAlert"
      :loading="inspectLoading"
      :error="inspectError"
      @close="inspectOpen = false"
    />
  </section>
</template>
