<script setup>
defineProps({
  loading: { type: Boolean, default: false },
  loaded: { type: Boolean, default: false },
})

defineEmits(['create', 'schedule', 'inspections', 'export', 'refresh'])
</script>

<template>
  <header class="flex flex-col justify-between gap-4 xl:flex-row xl:items-center">
    <div class="min-w-0">
      <div class="flex flex-wrap items-center gap-3">
        <h1 class="text-xl font-semibold tracking-tight text-af-text-primary sm:text-2xl">
          Vehicle Maintenance &amp; Work Orders
        </h1>
        <button
          type="button"
          class="inline-flex items-center gap-1.5 rounded-full bg-af-accent-success-soft px-2.5 py-1 text-[11px] font-medium text-status-success transition hover:opacity-85 disabled:opacity-70"
          :disabled="loading"
          @click="$emit('refresh')"
        >
          <span class="h-1.5 w-1.5 rounded-full bg-status-success" :class="loading ? 'animate-ping' : 'animate-pulse'"></span>
          {{ loading ? 'Syncing Maintenance...' : loaded ? 'Maintenance Data Synced' : 'Connect to Maintenance API' }}
        </button>
      </div>
      <p class="mt-1 max-w-2xl text-xs text-af-text-secondary sm:text-[13px]">
        Manage scheduled preventive maintenance, urgent repairs, routine inspections, and recorded service due dates.
      </p>
    </div>

    <div class="flex flex-wrap items-center gap-2 xl:shrink-0">
      <button
        type="button"
        class="inline-flex h-9 items-center gap-1.5 whitespace-nowrap rounded-lg bg-af-accent-primary px-3 text-xs font-semibold text-af-text-inverse shadow-sm transition hover:bg-af-accent-primary-strong"
        @click="$emit('create')"
      >
        <span aria-hidden="true">+</span>
        Create Work Order
      </button>
      <button
        type="button"
        class="h-9 whitespace-nowrap rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-xs font-medium text-af-text-primary transition hover:bg-af-bg-subtle"
        @click="$emit('schedule')"
      >
        Schedule Service
      </button>
      <button
        type="button"
        class="h-9 whitespace-nowrap rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-xs font-medium text-af-text-primary transition hover:bg-af-bg-subtle"
        @click="$emit('inspections')"
      >
        Inspections Log
      </button>
      <button
        type="button"
        class="h-9 whitespace-nowrap rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-xs font-medium text-af-text-primary transition hover:bg-af-bg-subtle"
        @click="$emit('export')"
      >
        Export Schedule
      </button>
    </div>
  </header>
</template>
