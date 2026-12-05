<script setup>
import StatusBadge from '@/components/common/StatusBadge.vue'
import { useDashboardStore } from '@/stores/dashboardStore'
import { useGeofenceStore } from '@/stores/geofenceStore'

const dashboard = useDashboardStore()
const geofence = useGeofenceStore()

async function immobilize(vehicle) {
  await geofence.toggleImmobilizer(vehicle.id ?? vehicle.vehicle_id)
}
</script>

<template>
  <section class="overflow-hidden rounded-[4px] border border-af-border-subtle bg-af-bg-surface">
    <header class="flex h-12 items-center justify-between border-b border-af-border-subtle px-4">
      <div>
        <h2 class="text-[11px] font-semibold">Live Fleet & Geofence View</h2>
        <p class="mt-0.5 text-[8px] text-af-text-muted">Vehicle, geofence, and real-time location tracking</p>
      </div>
      <span class="flex items-center gap-1.5 text-[8px] text-af-accent-success">
        <span class="h-1.5 w-1.5 rounded-full bg-af-accent-success"></span>Live Tracking
      </span>
    </header>
    <div class="max-h-[260px] overflow-auto">
      <table v-if="dashboard.liveVehicles.length" class="w-full text-left">
        <thead class="sticky top-0 bg-af-bg-surface">
          <tr class="border-b border-af-border-subtle">
            <th class="px-4 py-2 text-[8px] text-af-text-muted">Vehicle</th>
            <th class="px-3 py-2 text-[8px] text-af-text-muted">Zone</th>
            <th class="px-3 py-2 text-[8px] text-af-text-muted">Speed</th>
            <th class="px-3 py-2 text-[8px] text-af-text-muted">Status</th>
            <th class="px-3 py-2 text-[8px] text-af-text-muted">Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="vehicle in dashboard.liveVehicles" :key="vehicle.id ?? vehicle.vehicle_id" class="border-b border-af-border-subtle/70 last:border-0">
            <td class="px-4 py-2.5">
              <p class="text-[9px] font-medium">{{ vehicle.name }}</p>
              <p class="mt-0.5 text-[8px] text-af-text-muted">{{ vehicle.plate_number ?? vehicle.plate }}</p>
            </td>
            <td class="px-3 py-2.5 text-[9px]">{{ vehicle.zone ?? '—' }}</td>
            <td class="px-3 py-2.5 text-[9px]">{{ vehicle.speed != null ? `${vehicle.speed} km/h` : '—' }}</td>
            <td class="px-3 py-2.5"><StatusBadge :status="vehicle.status" /></td>
            <td class="px-3 py-2.5">
              <button type="button" class="rounded border border-af-accent-danger/30 px-2 py-1 text-[8px] text-af-accent-danger" @click="immobilize(vehicle)">
                Immobilize
              </button>
            </td>
          </tr>
        </tbody>
      </table>
      <p v-else class="px-4 py-10 text-center text-[10px] text-af-text-muted">No live fleet telemetry available.</p>
    </div>
  </section>
</template>
