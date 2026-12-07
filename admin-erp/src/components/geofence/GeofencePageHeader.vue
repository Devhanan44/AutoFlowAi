<script setup>
defineProps({
  lastUpdated: { type: [Date, null], default: null },
  loading: { type: Boolean, default: false },
  connected: { type: Boolean, default: false },
})
defineEmits(['sync', 'create'])
</script>

<template>
  <header class="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
    <div>
      <div class="flex flex-wrap items-center gap-3">
        <h1 class="text-2xl font-semibold tracking-tight text-af-text-primary sm:text-[30px]">Geofencing &amp; Alerts</h1>
        <span class="inline-flex items-center gap-2 rounded-full border border-af-accent-success/30 bg-af-accent-success-soft px-3 py-1 text-xs font-medium text-af-accent-success">
          <span class="h-2 w-2 rounded-full bg-af-accent-success"></span>{{ connected ? 'Live fleet data' : 'Live updates connecting' }}
        </span>
      </div>
      <p class="mt-1 text-sm text-af-text-muted">
        {{ lastUpdated ? `Last updated ${lastUpdated.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })}` : 'Monitor fleet zones and safety events' }}
      </p>
    </div>
    <div class="flex gap-2">
      <button type="button" class="rounded-lg border border-af-border-strong bg-af-bg-card px-4 py-2 text-sm font-medium text-af-text-primary shadow-sm transition hover:bg-af-bg-subtle disabled:opacity-60" :disabled="loading" @click="$emit('sync')">
        <span :class="{ 'animate-spin': loading }" class="mr-1 inline-block">⟳</span>{{ loading ? 'Syncing…' : 'Sync data' }}
      </button>
      <button type="button" class="rounded-lg bg-af-accent-primary px-4 py-2 text-sm font-semibold text-af-text-inverse shadow-sm hover:opacity-90" @click="$emit('create')">+ Add geofence</button>
    </div>
  </header>
</template>
