<script setup>
defineProps({
  lastUpdated: { type: [Date, null], default: null },
  loading: { type: Boolean, default: false },
  connected: { type: Boolean, default: false },
})
defineEmits(['sync', 'add'])
</script>

<template>
  <header class="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
    <div>
      <div class="flex flex-wrap items-center gap-3">
        <h1 class="text-2xl font-semibold tracking-tight text-af-text-primary sm:text-[30px]">Staff Management</h1>
        <span class="inline-flex items-center gap-2 rounded-full border border-af-accent-primary/20 bg-af-accent-primary-soft px-3 py-1 text-xs font-medium text-af-accent-primary">
          <span class="h-2 w-2 rounded-full" :class="connected ? 'bg-af-accent-success' : 'bg-af-accent-warning'"></span>
          {{ connected ? 'Live staff data' : 'Live updates connecting' }}
        </span>
      </div>
      <p class="mt-1 text-sm text-af-text-muted">
        {{ lastUpdated ? `Last updated ${lastUpdated.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })}` : 'Manage drivers, mechanics, dispatch, and workshop teams.' }}
      </p>
    </div>
    <div class="flex gap-2">
      <button type="button" class="rounded-lg border border-af-border-strong bg-af-bg-card px-4 py-2 text-sm font-medium text-af-text-primary shadow-sm transition hover:bg-af-bg-subtle disabled:opacity-60" :disabled="loading" @click="$emit('sync')">
        <span class="mr-1 inline-block" :class="{ 'animate-spin': loading }">⟳</span>{{ loading ? 'Syncing…' : 'Sync data' }}
      </button>
      <button type="button" class="rounded-lg bg-af-bg-sidebar px-4 py-2 text-sm font-semibold text-af-text-inverse shadow-sm hover:opacity-90" @click="$emit('add')">+ Add new staff</button>
    </div>
  </header>
</template>
