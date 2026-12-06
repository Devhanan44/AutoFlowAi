<script setup>
import { computed } from 'vue'

const props = defineProps({
  summary: { type: Object, required: true },
})
const emit = defineEmits(['inspect'])

const items = computed(() => [
  { key: 'violation', label: 'Outstanding Violations', count: props.summary.outstanding_violations, tone: 'text-af-accent-danger' },
  { key: 'pending_inspections', label: 'Pending Inspections', count: props.summary.pending_inspections, tone: 'text-af-accent-warning' },
  { key: 'speeding', label: 'Speeding Incidents', count: props.summary.speeding_incidents, tone: 'text-af-accent-danger' },
  { key: 'driver_certification', label: 'Overdue Driver Certifications', count: props.summary.overdue_driver_certifications, tone: 'text-af-accent-warning' },
  { key: 'missing_log', label: 'Missing ELD Logs', count: props.summary.missing_logs, tone: 'text-af-accent-danger' },
  { key: 'vehicle_recall', label: 'Vehicle Recalls', count: props.summary.vehicle_recalls, tone: 'text-af-accent-danger' },
])
</script>

<template>
  <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-sm">
    <h2 class="text-base font-semibold text-af-text-primary">Critical Alerts &amp; Violations</h2>
    <div class="mt-3 grid grid-cols-2 gap-3 border-b border-af-border-subtle pb-3">
      <button
        v-for="item in items.slice(0, 2)"
        :key="item.key"
        type="button"
        class="flex items-center gap-3 rounded-lg text-left hover:bg-af-bg-subtle"
        :aria-label="`Inspect ${item.count} ${item.label}`"
        @click="emit('inspect', item.key)"
      >
        <span class="text-3xl font-semibold tabular-nums" :class="item.tone">{{ item.count }}</span>
        <span class="text-sm text-af-text-primary">{{ item.label }}</span>
      </button>
    </div>
    <div class="mt-2 grid gap-1">
      <button
        v-for="item in items.slice(2)"
        :key="item.key"
        type="button"
        class="flex min-h-8 items-center gap-2 rounded-md px-1 text-left text-sm hover:bg-af-bg-subtle"
        @click="emit('inspect', item.key)"
      >
        <span class="w-6 text-right font-semibold tabular-nums" :class="item.tone">{{ item.count }}</span>
        <span class="text-af-text-secondary">{{ item.label }}</span>
        <span class="ml-auto text-xs text-af-text-muted">Inspect</span>
      </button>
    </div>
  </article>
</template>
