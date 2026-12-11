<script setup>
import { ref } from 'vue'
import FleetMapCanvas from '@/components/operations-map/FleetMapCanvas.vue'
import LiveMapFilterBar from '@/components/operations-map/LiveMapFilterBar.vue'
import LiveMapHeader from '@/components/operations-map/LiveMapHeader.vue'
import LiveVehiclesListPanel from '@/components/operations-map/LiveVehiclesListPanel.vue'
import RouteZoneModal from '@/components/operations-map/RouteZoneModal.vue'
import VehicleTelemetryDrawer from '@/components/operations-map/VehicleTelemetryDrawer.vue'
import { useLiveOperationsMap } from '@/composables/useLiveOperationsMap'

const operations = useLiveOperationsMap()
const {
  dashboard,
  geofence,
  isConnected,
  socketError,
  activeFilter,
  listSearch,
  error,
  actionBusyId,
  savingZone,
  vehicleCounts,
  visibleVehicles,
  selectedVehicle,
  trackedVehicleId,
} = operations
const zoneModalOpen = ref(false)
const telemetryVehicle = ref(null)
const activeLayer = ref('dark')
const trafficAvailable = Boolean(import.meta.env.VITE_TRAFFIC_TILE_URL)

async function saveZone(payload) {
  await operations.createZone(payload)
  zoneModalOpen.value = false
}

async function toggleImmobilizer(vehicle) {
  const action = vehicle.immobilized ? 'release the immobilizer' : 'trigger the immobilizer'
  if (!window.confirm(`Are you sure you want to ${action} for ${vehicle.plate_number || vehicle.name}?`)) return
  await operations.toggleImmobilizer(vehicle)
}
</script>

<template>
  <div class="space-y-4">
    <LiveMapHeader
      :connected="isConnected"
      :loading="geofence.loading"
      :last-updated="geofence.lastUpdated"
      @sync="operations.sync"
      @add-zone="zoneModalOpen = true"
    />

    <LiveMapFilterBar
      v-model="activeFilter"
      v-model:search="dashboard.searchQuery"
      v-model:active-layer="activeLayer"
      :counts="vehicleCounts"
      :traffic-available="trafficAvailable"
    />

    <p
      v-if="error || socketError || geofence.error"
      class="rounded-lg border border-af-accent-warning/30 bg-af-accent-warning-soft px-4 py-3 text-sm text-af-text-primary"
      role="alert"
    >{{ error || geofence.error || socketError }}</p>

    <div class="grid items-start gap-4 2xl:grid-cols-[minmax(0,1.8fr)_minmax(360px,0.9fr)]">
      <FleetMapCanvas
        :vehicles="visibleVehicles"
        :zones="geofence.zones"
        :selected-vehicle="selectedVehicle"
        :tracked-vehicle-id="trackedVehicleId"
        :active-layer="activeLayer"
        @select-vehicle="operations.selectVehicle"
      />
      <LiveVehiclesListPanel
        v-model:search="listSearch"
        :vehicles="visibleVehicles"
        :loading="geofence.loading"
        :busy-id="actionBusyId"
        @track="operations.trackVehicle"
        @telemetry="telemetryVehicle = $event"
        @immobilize="toggleImmobilizer"
      />
    </div>

    <section class="grid gap-3 sm:grid-cols-3">
      <article class="rounded-xl border border-af-border-subtle bg-af-bg-card px-4 py-3 shadow-sm">
        <p class="text-xs text-af-text-muted">Fleet vehicles</p>
        <p class="mt-1 text-xl font-semibold text-af-text-primary">{{ vehicleCounts.all }}</p>
      </article>
      <article class="rounded-xl border border-af-border-subtle bg-af-bg-card px-4 py-3 shadow-sm">
        <p class="text-xs text-af-text-muted">On active trips</p>
        <p class="mt-1 text-xl font-semibold text-af-text-primary">{{ vehicleCounts.on_trip }}</p>
      </article>
      <article class="rounded-xl border border-af-border-subtle bg-af-bg-card px-4 py-3 shadow-sm">
        <p class="text-xs text-af-text-muted">Open vehicle alerts</p>
        <p class="mt-1 text-xl font-semibold text-af-text-primary">{{ geofence.openAlertCount }}</p>
      </article>
    </section>

    <RouteZoneModal :open="zoneModalOpen" :saving="savingZone" @close="zoneModalOpen = false" @save="saveZone" />
    <VehicleTelemetryDrawer :vehicle="telemetryVehicle" @close="telemetryVehicle = null" />
  </div>
</template>
