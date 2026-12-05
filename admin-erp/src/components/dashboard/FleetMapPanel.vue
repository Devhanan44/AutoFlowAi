<script setup>
import LiveFleetMap from '@/components/geofence/LiveFleetMap.vue'

defineProps({
  vehicles: { type: Array, default: () => [] },
  zones: { type: Array, default: () => [] },
  demoMode: { type: Boolean, default: false },
})
</script>

<template>
  <section class="overflow-hidden rounded-xl border border-af-border-subtle bg-white shadow-sm">
    <header class="flex flex-col gap-4 border-b border-af-border-subtle px-5 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-6">
      <div>
        <h2 class="text-lg font-semibold text-slate-900 sm:text-xl">Fleet &amp; geofence map</h2>
        <p class="mt-1 text-sm text-af-text-muted">Vehicle locations and operating zones</p>
      </div>
      <div class="flex flex-wrap items-center gap-4 text-sm text-slate-600">
        <span class="inline-flex items-center gap-2"><i class="h-2.5 w-2.5 rounded-full bg-emerald-500"></i>Moving</span>
        <span class="inline-flex items-center gap-2"><i class="h-2.5 w-2.5 rounded-full bg-af-accent-primary"></i>Idle</span>
        <span class="inline-flex items-center gap-2"><i class="h-2.5 w-2.5 rounded-full bg-red-500"></i>Alert</span>
        <span v-if="demoMode" class="rounded-full bg-amber-50 px-2.5 py-1 text-xs font-medium text-amber-800">Demo map</span>
      </div>
    </header>
    <LiveFleetMap :vehicles="vehicles" :zones="zones" embedded />
  </section>
</template>
