<script setup>
import { onMounted, watch } from 'vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useWebSocket } from '@/composables/useWebSocket'
import { useGeofenceStore } from '@/stores/geofenceStore'
import LiveFleetMap from '@/components/geofence/LiveFleetMap.vue'
import SecurityAlertFeed from '@/components/geofence/SecurityAlertFeed.vue'
import GeofenceZoneEditor from '@/components/geofence/GeofenceZoneEditor.vue'

const geofence = useGeofenceStore()
const { pushAlert } = useDynamicAlert()
const socket = useWebSocket()

onMounted(async () => {
  socket.connect()
  try {
    await geofence.fetchZones()
  } catch (error) {
    pushAlert(error.message, 'warning')
  }
})

watch(socket.lastMessage, (message) => {
  if (!message) return
  geofence.ingestTelemetryPoint(message)
  if (message.alert) {
    pushAlert(message.alert.message || message.alert.type || 'Geo-fence alert', 'danger')
  }
})

async function createZone(payload) {
  try {
    await geofence.createZone(payload)
    pushAlert('Geo-fence zone created.', 'success')
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
}

async function toggleImmobilizer(vehicleId) {
  try {
    await geofence.toggleImmobilizer(vehicleId)
    pushAlert('Immobilizer command sent.', 'warning')
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
}
</script>

<template>
  <section class="page">
    <header class="page-heading">
      <div><p class="eyebrow">FLEET SECURITY</p><h1>Live geo-fence</h1><p>Watch telemetry, safety alerts, and geo-fence boundaries.</p></div>
      <span class="connection" :class="{ connected: socket.isConnected }">
        <i></i>{{ socket.isConnected ? 'Live connection' : 'Reconnecting' }}
      </span>
    </header>
    <p v-if="socket.error" class="notice" role="status">{{ socket.error }}</p>
    <p v-if="geofence.error" class="notice" role="status">{{ geofence.error }}</p>
    <div class="map-grid">
      <LiveFleetMap :vehicles="geofence.liveVehicles" :zones="geofence.zones" />
      <div class="side-panel">
        <SecurityAlertFeed
          :alerts="geofence.alerts"
          :vehicles="geofence.liveVehicles"
          @toggle-immobilizer="toggleImmobilizer"
        />
        <GeofenceZoneEditor @create="createZone" />
      </div>
    </div>
  </section>
</template>

<style scoped>
.page {
  display: grid;
  gap: 1.3rem;
}

.page-heading {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

h1,
.page-heading p {
  margin: 0;
}

h1 {
  margin: 0.3rem 0;
  font-size: clamp(1.8rem, 3vw, 2.4rem);
}

.page-heading p:not(.eyebrow) {
  color: var(--text-muted);
}

.eyebrow {
  margin: 0;
  color: var(--accent-primary);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.13em;
}

.connection {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.55rem 0.7rem;
  border: 1px solid var(--border-subtle);
  border-radius: 999px;
  color: var(--accent-warning);
  font-size: 0.8rem;
}

.connection i {
  width: 0.45rem;
  height: 0.45rem;
  border-radius: 50%;
  background: currentColor;
}

.connection.connected {
  color: var(--accent-success);
}

.notice {
  margin: 0;
  color: var(--accent-warning);
}

.map-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.6fr) minmax(18rem, 0.8fr);
  align-items: start;
  gap: 1rem;
}

.side-panel {
  display: grid;
  gap: 1rem;
}

@media (max-width: 1050px) {
  .map-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 560px) {
  .page-heading {
    flex-direction: column;
  }
}
</style>
