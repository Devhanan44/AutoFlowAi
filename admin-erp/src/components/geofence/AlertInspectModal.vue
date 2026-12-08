<script setup>
defineProps({
  open: { type: Boolean, default: false },
  alert: { type: Object, default: null },
  loading: { type: Boolean, default: false },
  error: { type: String, default: '' },
})
defineEmits(['close'])
</script>

<template>
  <div v-if="open" class="fixed inset-0 z-[1100] grid place-items-center bg-af-bg-sidebar/50 p-4" @click.self="$emit('close')">
    <section class="w-full max-w-lg rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-2xl" role="dialog" aria-modal="true" aria-labelledby="inspect-alert-title">
      <header class="flex items-start justify-between gap-4">
        <div><p class="text-xs font-semibold uppercase tracking-wide text-af-accent-danger">Alert inspection</p><h2 id="inspect-alert-title" class="mt-1 text-lg font-semibold text-af-text-primary">{{ alert?.title || 'Alert details' }}</h2></div>
        <button type="button" class="grid h-8 w-8 place-items-center rounded-md text-xl text-af-text-muted hover:bg-af-bg-subtle" aria-label="Close dialog" @click="$emit('close')">×</button>
      </header>
      <p v-if="loading" class="py-8 text-sm text-af-text-muted">Loading alert details…</p>
      <p v-else-if="error" class="mt-4 rounded-lg bg-af-accent-danger-soft p-3 text-sm text-af-accent-danger" role="alert">{{ error }}</p>
      <div v-else-if="alert" class="mt-5 grid gap-4 text-sm">
        <p class="leading-6 text-af-text-secondary">{{ alert.message || alert.description || 'No further description was provided.' }}</p>
        <dl class="grid grid-cols-2 gap-3 rounded-lg bg-af-bg-subtle p-4">
          <div><dt class="text-xs text-af-text-muted">Severity</dt><dd class="mt-1 font-medium capitalize text-af-text-primary">{{ alert.severity || 'warning' }}</dd></div>
          <div><dt class="text-xs text-af-text-muted">Status</dt><dd class="mt-1 font-medium capitalize text-af-text-primary">{{ alert.status || 'open' }}</dd></div>
          <div><dt class="text-xs text-af-text-muted">Vehicle</dt><dd class="mt-1 font-medium text-af-text-primary">{{ alert.vehicle_id ?? 'Not assigned' }}</dd></div>
          <div><dt class="text-xs text-af-text-muted">Geofence</dt><dd class="mt-1 font-medium text-af-text-primary">{{ alert.zone_id ?? 'Not assigned' }}</dd></div>
          <div class="col-span-2"><dt class="text-xs text-af-text-muted">Occurred</dt><dd class="mt-1 font-medium text-af-text-primary">{{ alert.created_at ? new Date(alert.created_at).toLocaleString() : '—' }}</dd></div>
        </dl>
      </div>
      <footer class="mt-5 flex justify-end"><button type="button" class="rounded-lg border border-af-border-subtle px-4 py-2 text-sm font-medium text-af-text-secondary hover:bg-af-bg-subtle" @click="$emit('close')">Close</button></footer>
    </section>
  </div>
</template>
