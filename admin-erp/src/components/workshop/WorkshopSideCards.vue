<script setup>
import { computed } from 'vue'

const props = defineProps({
  maintenanceLogs: { type: Array, default: () => [] },
  deductions: { type: Array, default: () => [] },
  parts: { type: Array, default: () => [] },
})

const serviceAlerts = [
  { vehicle: 'Toyota Prado (LEA-24-901)', km: '89,450 km', due: 'Due in 550 km · Engine Oil & Filter Change' },
  { vehicle: 'Suzuki Cultus (ISL-22-410)', km: '124,200 km', due: 'Due in 800 km · Front Brake Pad inspection' },
  { vehicle: 'Toyota Corolla (LHR-19-402)', km: '98,100 km', due: 'Due in 1,200 km · Tyre Rotation & Balance' },
]
const activity = computed(() => [
  ...props.maintenanceLogs.filter((log) => (log.parts_used || []).length).map((log) => ({
    id: `job-${log.id}`,
    title: `Job #AF-${String(log.id).padStart(3, '0')} · Vehicle ${log.vehicle_id}`,
    detail: (log.parts_used || []).map((usage) => {
      const part = props.parts.find((item) => String(item.id) === String(usage.part_id))
      return `${usage.quantity} × ${part?.name || `Part #${usage.part_id}`}`
    }).join(', ') || log.description,
    created_at: log.created_at,
  })),
  ...props.deductions.map((item) => {
    const part = props.parts.find((row) => String(row.id) === String(item.part_id))
    return {
      id: `issue-${item.id}`,
      title: `Stock issue · ${part?.name || `Part #${item.part_id}`}`,
      detail: `${item.quantity} unit${item.quantity === 1 ? '' : 's'} · ${item.reason}`,
      created_at: item.created_at,
    }
  }),
].sort((a, b) => new Date(b.created_at) - new Date(a.created_at)).slice(0, 4))
</script>

<template>
  <div class="grid gap-3">
    <section class="rounded-lg border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <h2 class="text-sm font-semibold text-af-text-primary">Predictive Odometer Service Alerts</h2>
      <p class="mt-1 text-[10px] text-af-text-muted">Example schedule preview · live odometer feed not connected</p>
      <ul class="mt-3 space-y-3">
        <li v-for="alert in serviceAlerts" :key="alert.vehicle" class="text-[11px]">
          <p class="font-semibold text-af-text-primary">{{ alert.vehicle }} · {{ alert.km }}</p>
          <p class="mt-0.5 text-af-text-secondary">{{ alert.due }}</p>
        </li>
      </ul>
    </section>
    <section class="rounded-lg border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <h2 class="text-sm font-semibold text-af-text-primary">Recent Auto-Deductions</h2>
      <ul v-if="activity.length" class="mt-3 space-y-3">
        <li v-for="item in activity" :key="item.id" class="border-l-2 border-emerald-500 pl-2.5 text-[11px]">
          <p class="font-semibold text-af-text-primary">{{ item.title }}</p>
          <p class="mt-0.5 text-af-text-secondary">{{ item.detail }} · {{ new Date(item.created_at).toLocaleDateString() }}</p>
        </li>
      </ul>
      <p v-else class="mt-3 text-xs text-af-text-muted">No parts have been deducted from job cards yet.</p>
    </section>
  </div>
</template>
