<script setup>
import { useDashboardStore } from '@/stores/dashboardStore'

const dashboard = useDashboardStore()

const severityClasses = (severity) => ({
  critical: 'bg-af-accent-danger/10 text-af-accent-danger',
  warning: 'bg-af-accent-warning/10 text-af-accent-warning',
  info: 'bg-af-accent-primary/10 text-af-accent-primary',
}[String(severity).toLowerCase()] || 'bg-af-border-subtle text-af-text-muted')
</script>

<template>
  <section class="rounded-[4px] border border-af-border-subtle bg-af-bg-surface">
    <header class="flex h-12 items-center justify-between border-b border-af-border-subtle px-4">
      <div>
        <h2 class="text-[11px] font-semibold">Live Security & Alerts</h2>
        <p class="mt-0.5 text-[8px] text-af-text-muted">Real-time alerts, geofence breaches, and safety events</p>
      </div>
      <button type="button" class="text-[8px] text-af-accent-primary">View all →</button>
    </header>
    <div v-if="dashboard.recentAlerts.length" class="divide-y divide-af-border-subtle/70 px-4">
      <article v-for="alert in dashboard.recentAlerts" :key="alert.id" class="flex items-start gap-3 py-3">
        <span class="grid h-6 w-6 shrink-0 place-items-center rounded-full text-[8px] font-bold" :class="severityClasses(alert.severity)">
          {{ String(alert.severity).slice(0, 2).toUpperCase() }}
        </span>
        <div class="min-w-0 flex-1">
          <p class="truncate text-[9px] font-semibold">{{ alert.title }}</p>
          <p class="mt-1 truncate text-[8px] text-af-text-muted">{{ alert.detail }}</p>
        </div>
        <time class="shrink-0 text-[8px] text-af-text-muted">{{ alert.time }}</time>
      </article>
    </div>
    <p v-else class="px-4 py-10 text-center text-[10px] text-af-text-muted">No live security alerts available.</p>
  </section>
</template>
