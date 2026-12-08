<script setup>
import { computed } from 'vue'

const props = defineProps({
  alerts: { type: Array, default: () => [] },
  demoMode: { type: Boolean, default: false },
})

const severityClasses = (severity) => ({
  critical: 'bg-red-100 text-red-700',
  danger: 'bg-red-100 text-red-700',
  high: 'bg-red-100 text-red-700',
  warning: 'bg-amber-100 text-amber-800',
  medium: 'bg-amber-100 text-amber-800',
  info: 'bg-blue-100 text-blue-700',
  low: 'bg-blue-100 text-blue-700',
}[String(severity).toLowerCase()] || 'bg-slate-100 text-slate-700')

const visibleAlerts = computed(() => props.alerts.slice(0, 5))
</script>

<template>
  <section class="overflow-hidden rounded-xl border border-af-border-subtle bg-white shadow-sm">
    <header class="flex items-center justify-between border-b border-af-border-subtle px-5 py-4 sm:px-6">
      <div>
        <h2 class="text-lg font-semibold text-slate-900 sm:text-xl">Live alerts</h2>
        <p class="mt-1 text-sm text-af-text-muted">Exceptions that may need attention</p>
      </div>
      <span class="rounded-full bg-red-50 px-3 py-1 text-sm font-semibold text-red-700">{{ alerts.length }}</span>
    </header>

    <div v-if="visibleAlerts.length" class="divide-y divide-slate-100">
      <article v-for="alert in visibleAlerts" :key="alert.id" class="flex gap-3 px-5 py-4 sm:px-6">
        <span class="mt-0.5 grid h-9 w-9 shrink-0 place-items-center rounded-full text-sm font-bold" :class="severityClasses(alert.severity)" aria-hidden="true">
          {{ String(alert.severity || 'info').slice(0, 1).toUpperCase() }}
        </span>
        <div class="min-w-0 flex-1">
          <div class="flex flex-wrap items-center justify-between gap-x-3 gap-y-1">
            <h3 class="text-sm font-semibold text-slate-900">{{ alert.title || alert.type || 'Fleet alert' }}</h3>
            <time class="text-xs text-af-text-muted">{{ alert.time || alert.created_at || 'Recently' }}</time>
          </div>
          <p class="mt-1 text-sm leading-5 text-slate-600">{{ alert.detail || alert.description || alert.message || 'Review this fleet event.' }}</p>
        </div>
      </article>
    </div>
    <p v-else class="px-6 py-10 text-center text-sm text-af-text-muted">No active alerts.</p>

    <div v-if="demoMode" class="border-t border-af-border-subtle bg-amber-50/70 px-5 py-3 text-xs text-amber-900 sm:px-6">
      Example alerts shown while live data is unavailable.
    </div>
  </section>
</template>
