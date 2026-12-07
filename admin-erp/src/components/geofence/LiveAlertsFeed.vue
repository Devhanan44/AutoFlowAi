<script setup>
import AlertCard from '@/components/geofence/AlertCard.vue'

defineProps({
  alerts: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  busyAlertId: { type: [Number, String], default: null },
})
defineEmits(['acknowledge', 'inspect'])
</script>

<template>
  <section class="flex min-h-[430px] flex-col overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <header class="flex items-center justify-between border-b border-af-border-subtle px-4 py-4">
      <h2 class="text-base font-semibold text-af-text-primary">Live Alerts &amp; Zone Breaches</h2>
      <span class="rounded-full bg-af-accent-danger-soft px-2.5 py-1 text-xs font-semibold text-af-accent-danger">{{ alerts.filter((alert) => alert.status !== 'acknowledged').length }}</span>
    </header>
    <div class="flex-1 space-y-2 overflow-y-auto p-3">
      <p v-if="loading && !alerts.length" class="py-8 text-center text-sm text-af-text-muted">Loading live alerts…</p>
      <AlertCard
        v-for="alert in alerts"
        :key="alert.id"
        :alert="alert"
        :busy="String(busyAlertId) === String(alert.id)"
        @acknowledge="$emit('acknowledge', $event)"
        @inspect="$emit('inspect', $event)"
      />
      <div v-if="!loading && !alerts.length" class="grid min-h-56 place-items-center text-center">
        <div><span class="text-3xl text-af-accent-success">✓</span><p class="mt-2 text-sm font-medium text-af-text-primary">All clear</p><p class="mt-1 text-xs text-af-text-muted">No active zone breaches or alerts.</p></div>
      </div>
    </div>
  </section>
</template>
