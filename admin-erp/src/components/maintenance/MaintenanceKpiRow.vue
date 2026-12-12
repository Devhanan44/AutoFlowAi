<script setup>
defineProps({
  metrics: { type: Object, required: true },
})

function formatPkr(amount) {
  return `PKR ${Number(amount || 0).toLocaleString('en-PK')}`
}
</script>

<template>
  <section class="grid gap-3 sm:grid-cols-2 2xl:grid-cols-4" aria-label="Maintenance summary">
    <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <p class="text-xs font-medium text-af-text-secondary">Active Repairs &amp; Jobs</p>
      <p class="mt-2 text-xl font-bold tracking-tight text-af-text-primary">{{ metrics.activeCount }}</p>
      <p class="mt-1 text-[11px] text-af-text-muted">
        {{ metrics.inProgressCount }} in progress · {{ metrics.waitingForParts }} awaiting parts
      </p>
      <span
        v-if="metrics.waitingForParts"
        class="mt-2 inline-flex rounded-full bg-af-accent-warning-soft px-2.5 py-1 text-[10px] font-semibold text-status-warning"
      >
        Awaiting parts: {{ metrics.waitingForParts }}
      </span>
    </article>

    <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <p class="text-xs font-medium text-af-text-secondary">Scheduled (Next 7 Days)</p>
      <p class="mt-2 text-xl font-bold tracking-tight text-af-text-primary">{{ metrics.scheduledNextWeekCount }}</p>
      <p class="mt-1 text-[11px] text-af-text-muted">From scheduled work orders</p>
      <span
        v-if="metrics.overdueCount"
        class="mt-2 inline-flex rounded-full bg-af-accent-danger-soft px-2.5 py-1 text-[10px] font-semibold text-status-danger"
      >
        {{ metrics.overdueCount }} overdue
      </span>
    </article>

    <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <p class="text-xs font-medium text-af-text-secondary">Completed (This Month)</p>
      <p class="mt-2 text-xl font-bold tracking-tight text-af-text-primary">{{ metrics.completedThisMonthCount }}</p>
      <p class="mt-1 text-[11px] text-af-text-muted">Based on completed work orders</p>
      <span class="mt-2 inline-flex rounded-full bg-af-accent-success-soft px-2.5 py-1 text-[10px] font-semibold text-status-success">
        Recorded completions
      </span>
    </article>

    <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <p class="text-xs font-medium text-af-text-secondary">Maint. Expenses (MTD)</p>
      <p class="mt-2 text-xl font-bold tracking-tight text-af-text-primary">
        {{ metrics.actualCostMtd == null ? 'Not recorded' : formatPkr(metrics.actualCostMtd) }}
      </p>
      <p class="mt-1 text-[11px] text-af-text-muted">
        {{ metrics.actualCostRecordCount }} completed work orders with actual cost
      </p>
      <span class="mt-2 inline-flex rounded-full bg-af-bg-subtle px-2.5 py-1 text-[10px] font-semibold text-af-text-secondary">
        Actuals only
      </span>
    </article>
  </section>
</template>
