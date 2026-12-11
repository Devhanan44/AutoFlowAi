<script setup>
defineProps({
  connected: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
  lastUpdated: { type: [Date, null], default: null },
})
defineEmits(['sync', 'add-zone'])
</script>

<template>
  <header class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
    <div>
      <div class="flex flex-wrap items-center gap-3">
        <h1 class="text-2xl font-bold tracking-tight text-af-text-primary sm:text-3xl">Live Operations Map</h1>
        <span
          class="inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-medium"
          :class="connected ? 'bg-af-accent-success-soft text-af-accent-success' : 'bg-af-accent-warning-soft text-af-accent-warning'"
        >
          <span class="h-2 w-2 rounded-full bg-current"></span>
          {{ connected ? 'Live telemetry connected' : 'Reconnecting to telemetry' }}
        </span>
      </div>
      <p class="mt-1 text-sm text-af-text-muted">Vehicle records, active trips, and operating zones</p>
    </div>
    <div class="flex flex-wrap items-center gap-3">
      <span class="text-xs text-af-text-muted">
        {{ lastUpdated ? `Last synced · ${lastUpdated.toLocaleTimeString()}` : 'Waiting for fleet data' }}
      </span>
      <button
        type="button"
        class="inline-flex min-h-10 items-center gap-2 rounded-lg bg-af-accent-primary px-4 text-sm font-semibold text-af-text-inverse transition hover:opacity-90 disabled:cursor-wait disabled:opacity-70"
        :disabled="loading"
        @click="$emit('sync')"
      >{{ loading ? 'Syncing…' : '↻ Sync data' }}</button>
      <button
        type="button"
        class="inline-flex min-h-10 items-center gap-2 rounded-lg border border-af-border-subtle bg-af-bg-surface px-4 text-sm font-semibold text-af-text-primary transition hover:bg-af-bg-subtle"
        @click="$emit('add-zone')"
      >＋ Add Route / Zone</button>
    </div>
  </header>
</template>
