<script setup>
import { computed } from 'vue'
import { useDashboardStore } from '@/stores/dashboardStore'

const props = defineProps({
  vehicles: { type: Array, default: () => [] },
  demoMode: { type: Boolean, default: false },
})

const dashboard = useDashboardStore()

const filteredVehicles = computed(() => {
  const query = dashboard.searchQuery.trim().toLowerCase()
  const vehicles = query
    ? props.vehicles.filter((vehicle) => [
      vehicle.plate_number,
      vehicle.name,
      vehicle.driver_name,
      vehicle.driver?.name,
      vehicle.location,
      vehicle.current_location,
      vehicle.zone,
      vehicle.status,
    ].some((value) => String(value ?? '').toLowerCase().includes(query)))
    : props.vehicles

  return vehicles.slice(0, 8)
})

function driverName(vehicle) {
  return vehicle.driver_name ?? vehicle.driver?.name ?? vehicle.driver ?? 'Unassigned'
}

function locationName(vehicle) {
  return vehicle.current_location ?? vehicle.location ?? vehicle.address ?? vehicle.zone ?? 'Location unavailable'
}

function statusClasses(status) {
  const normalized = String(status ?? '').toLowerCase()
  if (normalized.includes('alert') || normalized.includes('breach')) return 'bg-red-50 text-red-700'
  if (normalized.includes('idle') || normalized.includes('available')) return 'bg-blue-50 text-blue-700'
  return 'bg-emerald-50 text-emerald-700'
}
</script>

<template>
  <section class="mt-7 overflow-hidden rounded-xl border border-af-border-subtle bg-white shadow-sm">
    <header class="flex flex-col gap-2 border-b border-af-border-subtle px-5 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-6">
      <div>
        <h2 class="text-lg font-semibold text-slate-900 sm:text-xl">Recent fleet activity</h2>
        <p class="mt-1 text-sm text-af-text-muted">Latest vehicle positions and operating status</p>
      </div>
      <span v-if="demoMode" class="w-fit rounded-full bg-amber-50 px-3 py-1 text-xs font-semibold text-amber-800">Example activity</span>
    </header>

    <div class="overflow-x-auto">
      <table class="w-full min-w-[760px] border-collapse text-left">
        <thead class="bg-slate-50">
          <tr>
            <th class="px-5 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500 sm:px-6">Vehicle</th>
            <th class="px-4 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">Driver</th>
            <th class="px-4 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">Current location</th>
            <th class="px-4 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">Status</th>
            <th class="px-4 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500">Zone</th>
            <th class="px-5 py-3 text-xs font-semibold uppercase tracking-wide text-slate-500 sm:px-6">Last update</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-slate-100">
          <tr v-for="vehicle in filteredVehicles" :key="vehicle.id ?? vehicle.vehicle_id ?? vehicle.plate_number" class="hover:bg-slate-50/70">
            <td class="whitespace-nowrap px-5 py-4 text-sm font-semibold text-slate-900 sm:px-6">
              {{ vehicle.plate_number ?? vehicle.name ?? vehicle.vehicle_id ?? 'Vehicle' }}
            </td>
            <td class="whitespace-nowrap px-4 py-4 text-sm text-slate-700">{{ driverName(vehicle) }}</td>
            <td class="px-4 py-4 text-sm text-slate-700">{{ locationName(vehicle) }}</td>
            <td class="whitespace-nowrap px-4 py-4">
              <span class="rounded-full px-2.5 py-1 text-xs font-semibold" :class="statusClasses(vehicle.status)">
                {{ vehicle.status || 'Unknown' }}
              </span>
            </td>
            <td class="whitespace-nowrap px-4 py-4 text-sm text-slate-700">{{ vehicle.zone || '—' }}</td>
            <td class="whitespace-nowrap px-5 py-4 text-sm text-slate-600 sm:px-6">
              {{ vehicle.last_update ?? vehicle.updated_at ?? '—' }}
            </td>
          </tr>
          <tr v-if="filteredVehicles.length === 0">
            <td colspan="6" class="px-6 py-10 text-center text-sm text-af-text-muted">
              {{ dashboard.searchQuery ? 'No vehicles match your search.' : 'No vehicle activity available.' }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
