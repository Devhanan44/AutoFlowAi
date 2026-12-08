<script setup>
import StatusBadge from '@/components/common/StatusBadge.vue'

defineProps({
  vehicles: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  search: { type: String, default: '' },
  busyId: { type: [Number, String], default: null },
})
const emit = defineEmits(['update:search', 'track', 'telemetry', 'immobilize'])

function statusLabel(vehicle) {
  if (vehicle.hasAlert) return 'critical'
  return String(vehicle.status || 'unknown').replaceAll('_', ' ')
}

function phoneHref(phone) {
  return `tel:${String(phone).replace(/[^\d+]/g, '')}`
}

function immobilizerUnavailable(vehicle) {
  const status = String(vehicle.status).toLowerCase().replaceAll('-', '_')
  return ['on_trip', 'moving', 'in_transit'].includes(status) && !vehicle.immobilized
}

function canTrack(vehicle) {
  return vehicle.latitude != null && vehicle.longitude != null
}
</script>

<template>
  <section class="flex max-h-[620px] min-h-[430px] flex-col overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <header class="border-b border-af-border-subtle px-4 py-3">
      <h2 class="text-sm font-semibold text-af-text-primary">Live Vehicles &amp; Active Trips</h2>
      <p class="mt-1 text-[11px] text-af-text-muted">{{ vehicles.length }} vehicles in current view</p>
      <label class="mt-3 flex h-9 items-center gap-2 rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 text-af-text-muted focus-within:border-af-accent-primary">
        <span aria-hidden="true">⌕</span>
        <input
          :value="search"
          type="search"
          class="min-w-0 flex-1 bg-transparent text-xs text-af-text-primary outline-none placeholder:text-af-text-muted"
          placeholder="Search by plate / driver..."
          aria-label="Search live vehicles by plate or driver"
          @input="emit('update:search', $event.target.value)"
        />
      </label>
    </header>

    <div class="flex-1 space-y-2 overflow-y-auto p-3">
      <template v-if="loading && !vehicles.length">
        <div v-for="index in 4" :key="index" class="animate-pulse rounded-lg border border-af-border-subtle p-4">
          <div class="h-4 w-2/3 rounded bg-af-bg-subtle"></div>
          <div class="mt-3 h-3 w-full rounded bg-af-bg-subtle"></div>
          <div class="mt-2 h-3 w-4/5 rounded bg-af-bg-subtle"></div>
        </div>
      </template>
      <article
        v-for="vehicle in vehicles"
        :key="vehicle.vehicle_id"
        class="rounded-lg border p-3"
        :class="vehicle.hasAlert ? 'border-af-accent-danger/30 bg-af-accent-danger-soft/50' : 'border-af-border-subtle bg-af-bg-surface'"
      >
        <div class="flex items-start justify-between gap-2">
          <div class="min-w-0">
            <h3 class="truncate text-xs font-semibold text-af-text-primary">{{ vehicle.plate_number || 'Plate unavailable' }} <span class="font-normal text-af-text-muted">— {{ vehicle.model || vehicle.name || 'Vehicle' }}</span></h3>
            <p class="mt-1 text-[11px] text-af-text-secondary">
              Status: <StatusBadge :status="statusLabel(vehicle)" />
              <span class="ml-1">{{ vehicle.speed_kmh == null ? '—' : `${vehicle.speed_kmh} km/h` }}</span>
            </p>
          </div>
        </div>
        <div class="mt-2 grid gap-1 text-[11px] text-af-text-secondary">
          <p>Driver: {{ vehicle.driver_name || 'Unassigned' }} <span v-if="vehicle.trip_id">· Trip {{ vehicle.trip_id }}</span></p>
          <p>{{ vehicle.location || vehicle.route || 'Location unavailable' }}</p>
          <p v-if="vehicle.route">Route: {{ vehicle.route }}</p>
          <p>Fuel: {{ vehicle.fuel_percent == null ? '—' : `${vehicle.fuel_percent}%` }} <span class="mx-1">·</span> Battery: {{ vehicle.battery_voltage == null ? '—' : `${vehicle.battery_voltage} V` }}</p>
          <p v-if="vehicle.immobilized" class="font-medium text-af-accent-danger">Immobilizer engaged</p>
        </div>
        <div class="mt-3 flex flex-wrap gap-1.5">
          <button
            type="button"
            :disabled="!canTrack(vehicle)"
            :title="canTrack(vehicle) ? 'Center the map on this vehicle' : 'No GPS coordinates are available'"
            class="rounded-md border border-af-border-subtle px-2 py-1 text-[10px] font-medium text-af-text-secondary hover:bg-af-bg-subtle disabled:cursor-not-allowed disabled:opacity-50"
            @click="emit('track', vehicle)"
          >⌖ Track</button>
          <button type="button" class="rounded-md border border-af-border-subtle px-2 py-1 text-[10px] font-medium text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('telemetry', vehicle)">⌁ View Telemetry</button>
          <a
            v-if="vehicle.driver_phone"
            :href="phoneHref(vehicle.driver_phone)"
            class="rounded-md border border-af-border-subtle px-2 py-1 text-[10px] font-medium text-af-text-secondary hover:bg-af-bg-subtle"
          >☎ Contact Driver</a>
          <button
            v-else
            type="button"
            disabled
            title="No driver phone number is assigned"
            class="cursor-not-allowed rounded-md border border-af-border-subtle px-2 py-1 text-[10px] text-af-text-muted"
          >☎ Contact unavailable</button>
          <button
            type="button"
            :disabled="busyId === vehicle.vehicle_id || immobilizerUnavailable(vehicle)"
            :title="immobilizerUnavailable(vehicle) ? 'Immobilizer request is unavailable while a vehicle is on a trip' : 'Persist requested state; remote vehicle hardware is not connected'"
            class="rounded-md border border-af-accent-danger/30 px-2 py-1 text-[10px] font-medium text-af-accent-danger hover:bg-af-accent-danger-soft disabled:cursor-not-allowed disabled:opacity-50"
            @click="emit('immobilize', vehicle)"
          >{{ busyId === vehicle.vehicle_id ? 'Saving…' : immobilizerUnavailable(vehicle) ? 'Unavailable on trip' : vehicle.immobilized ? 'Release Immobilizer' : 'Trigger Immobilizer' }}</button>
        </div>
      </article>
      <p v-if="!loading && !vehicles.length" class="px-3 py-10 text-center text-xs text-af-text-muted">No vehicles match this filter.</p>
    </div>
  </section>
</template>
