<script setup>
import { DATE_RANGE_OPTIONS } from '@/stores/reportsStore'

defineProps({
  dateRange: { type: String, required: true },
  syncing: { type: Boolean, default: false },
  isLive: { type: Boolean, default: false },
  hasError: { type: Boolean, default: false },
})

defineEmits(['update:dateRange', 'sync', 'open-schedule', 'open-export'])
</script>

<template>
  <header class="flex flex-col justify-between gap-4 xl:flex-row xl:items-center">
    <div class="min-w-0">
      <div class="flex flex-wrap items-center gap-3">
        <h1 class="text-xl font-semibold tracking-tight text-af-text-primary sm:text-2xl">
          Reports &amp; Analytics
        </h1>
        <button
          type="button"
          class="inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[11px] font-medium transition hover:opacity-85"
          :class="
            hasError
              ? 'bg-af-accent-danger-soft text-status-danger'
              : isLive
                ? 'bg-af-accent-success-soft text-status-success'
                : 'bg-af-bg-subtle text-af-text-secondary'
          "
          :disabled="syncing"
          @click="$emit('sync')"
        >
          <span
            class="h-1.5 w-1.5 rounded-full"
            :class="[
              hasError ? 'bg-status-danger' : isLive ? 'bg-status-success' : 'bg-af-text-muted',
              syncing ? 'animate-ping' : 'animate-pulse',
            ]"
          ></span>
          {{ syncing ? 'Syncing Data...' : hasError ? 'Sync Failed · Retry' : isLive ? 'Live Data Sync' : 'Connecting...' }}
        </button>
      </div>
      <p class="mt-1 max-w-xl text-xs text-af-text-secondary sm:text-[13px]">
        Monitor recorded booking value, fleet utilization, B2B vs. retail activity, and tracked operating costs.
      </p>
      <p class="mt-1 max-w-2xl text-[11px] text-af-text-muted">
        Booking settlements and tax rates are not configured; operating costs include only recorded workshop, priced parts, tolls, and challans.
      </p>
    </div>

    <div class="flex flex-wrap items-center gap-2 xl:shrink-0 xl:flex-nowrap">
      <div class="relative inline-flex items-center">
        <svg
          width="16"
          height="16"
          viewBox="0 0 20 20"
          class="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-af-text-muted"
          fill="none"
          stroke="currentColor"
          stroke-width="1.75"
          aria-hidden="true"
        >
          <rect x="3" y="4" width="14" height="13" rx="2" />
          <path d="M6.5 2.5v3M13.5 2.5v3M3 8h14" stroke-linecap="round" />
        </svg>
        <select
          :value="dateRange"
          aria-label="Select reporting date range"
          class="h-9 appearance-none rounded-lg border border-af-border-strong bg-af-bg-surface pl-9 pr-8 text-xs font-medium text-af-text-primary shadow-sm outline-none transition hover:bg-af-bg-subtle focus:border-af-accent-primary"
          @change="$emit('update:dateRange', $event.target.value)"
        >
          <option v-for="option in DATE_RANGE_OPTIONS" :key="option.id" :value="option.id">
            {{ option.label }}
          </option>
        </select>
        <svg
          width="14"
          height="14"
          viewBox="0 0 20 20"
          class="pointer-events-none absolute right-2.5 top-1/2 h-4 w-4 -translate-y-1/2 text-af-text-muted"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
          aria-hidden="true"
        >
          <path d="m6 8 4 4 4-4" stroke-linecap="round" stroke-linejoin="round" />
        </svg>
      </div>

      <button
        type="button"
        class="inline-flex h-9 shrink-0 items-center gap-2 whitespace-nowrap rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-xs font-medium text-af-text-primary shadow-sm transition hover:bg-af-bg-subtle"
        @click="$emit('open-schedule')"
      >
        <svg
          width="16"
          height="16"
          viewBox="0 0 20 20"
          class="h-4 w-4 shrink-0 text-af-text-secondary"
          fill="none"
          stroke="currentColor"
          stroke-width="1.75"
          aria-hidden="true"
        >
          <circle cx="10" cy="10" r="7" />
          <path d="M10 6.5v3.8l2.5 1.5" stroke-linecap="round" />
        </svg>
        Schedule Report
      </button>

      <button
        type="button"
        class="inline-flex h-9 shrink-0 items-center gap-1.5 whitespace-nowrap rounded-lg bg-af-accent-primary px-3.5 text-xs font-semibold text-af-text-inverse shadow-sm transition hover:bg-af-accent-primary-strong"
        @click="$emit('open-export')"
      >
        <span>+ Export Full Report (PDF/CSV)</span>
      </button>
    </div>
  </header>
</template>
