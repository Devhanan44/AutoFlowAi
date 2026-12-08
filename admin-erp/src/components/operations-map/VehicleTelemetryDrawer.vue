<script setup>
defineProps({
  vehicle: { type: Object, default: null },
})
defineEmits(['close'])
</script>

<template>
  <div v-if="vehicle" class="fixed inset-0 z-[1050] bg-af-bg-sidebar/40" @click.self="$emit('close')">
    <aside class="absolute inset-y-0 right-0 flex w-full max-w-md flex-col border-l border-af-border-subtle bg-af-bg-card shadow-2xl" role="dialog" aria-modal="true" aria-label="Vehicle telemetry">
      <header class="flex items-start justify-between border-b border-af-border-subtle px-5 py-4">
        <div>
          <p class="text-xs font-medium uppercase tracking-wide text-af-text-muted">Vehicle telemetry</p>
          <h2 class="mt-1 text-lg font-semibold text-af-text-primary">{{ vehicle.plate_number || vehicle.name }}</h2>
        </div>
        <button type="button" class="grid h-8 w-8 place-items-center rounded-md text-xl text-af-text-muted hover:bg-af-bg-subtle" aria-label="Close telemetry panel" @click="$emit('close')">×</button>
      </header>
      <div class="flex-1 space-y-4 overflow-y-auto p-5">
        <dl class="grid grid-cols-2 gap-3">
          <div v-for="item in [
            ['Vehicle', vehicle.model || vehicle.name],
            ['Status', String(vehicle.status || 'Unknown').replaceAll('_', ' ')],
            ['Speed', vehicle.speed_kmh == null ? 'Unavailable' : `${vehicle.speed_kmh} km/h`],
            ['Driver', vehicle.driver_name || 'Unassigned'],
            ['Trip ID', vehicle.trip_id ?? 'No active trip'],
            ['Location', vehicle.location || 'Unavailable'],
            ['Route', vehicle.route || 'Unavailable'],
            ['Fuel', vehicle.fuel_percent == null ? 'Unavailable' : `${vehicle.fuel_percent}%`],
            ['Battery', vehicle.battery_voltage == null ? 'Unavailable' : `${vehicle.battery_voltage} V`],
            ['GPS', vehicle.latitude != null && vehicle.longitude != null ? `${vehicle.latitude}, ${vehicle.longitude}` : 'No GPS fix'],
            ['Immobilizer', vehicle.immobilized ? 'Engaged' : 'Released'],
          ]" :key="item[0]" class="rounded-lg border border-af-border-subtle bg-af-bg-subtle p-3">
            <dt class="text-[11px] text-af-text-muted">{{ item[0] }}</dt>
            <dd class="mt-1 break-words text-sm font-medium capitalize text-af-text-primary">{{ item[1] }}</dd>
          </div>
        </dl>
        <p class="text-xs leading-5 text-af-text-muted">Values not reported by the vehicle or connected sensors are shown as unavailable.</p>
      </div>
    </aside>
  </div>
</template>
