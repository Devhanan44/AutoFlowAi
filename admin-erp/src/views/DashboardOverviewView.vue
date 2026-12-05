<script setup>
import { computed, onMounted } from 'vue'
import { useDashboardStore } from '@/stores/dashboardStore'
import { useGeofenceStore } from '@/stores/geofenceStore'
import ActivityTable from '@/components/dashboard/ActivityTable.vue'
import AlertsPanel from '@/components/dashboard/AlertsPanel.vue'
import FleetMapPanel from '@/components/dashboard/FleetMapPanel.vue'
import KpiGrid from '@/components/dashboard/KpiGrid.vue'
import PageHeader from '@/components/dashboard/PageHeader.vue'
import { sampleAlerts, sampleKpis, sampleVehicles, sampleZones } from '@/components/dashboard/dashboardSamples'

const dashboard = useDashboardStore()
const geofence = useGeofenceStore()

const hasLiveData = computed(() =>
  dashboard.vehicleCount > 0
  || dashboard.liveVehicles.length > 0
  || dashboard.recentAlerts.length > 0
  || dashboard.bookings.length > 0,
)
const demoMode = computed(() => !hasLiveData.value)
const visibleVehicles = computed(() => hasLiveData.value ? dashboard.liveVehicles : sampleVehicles)
const visibleZones = computed(() => hasLiveData.value ? geofence.zones : sampleZones)
const visibleAlerts = computed(() => hasLiveData.value ? dashboard.recentAlerts : sampleAlerts)
const visibleKpis = computed(() => hasLiveData.value ? dashboard.kpiCards : sampleKpis)

onMounted(async () => {
  await dashboard.fetchDashboard()
  if (!geofence.zones.length) {
    try {
      await geofence.fetchZones()
    } catch {
      // The dashboard remains usable when optional telemetry services are unavailable.
    }
  }
})
</script>

<template>
  <div>
    <PageHeader :demo-mode="demoMode" :loading="dashboard.loading" @sync="dashboard.syncStats" />
    <KpiGrid :kpis="visibleKpis" />

    <div class="grid items-start gap-5 2xl:grid-cols-[minmax(0,1.8fr)_minmax(380px,0.9fr)]">
      <FleetMapPanel :vehicles="visibleVehicles" :zones="visibleZones" :demo-mode="demoMode" />
      <AlertsPanel :alerts="visibleAlerts" :demo-mode="demoMode" />
    </div>

    <ActivityTable :vehicles="visibleVehicles" :demo-mode="demoMode" />
  </div>
</template>
