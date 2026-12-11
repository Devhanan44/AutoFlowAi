<script setup>
import { computed } from 'vue'

const props = defineProps({
  parts: { type: Array, default: () => [] },
  maintenanceLogs: { type: Array, default: () => [] },
  deductions: { type: Array, default: () => [] },
})

const inventoryTotal = computed(() => props.parts.reduce((sum, part) => sum + Number(part.quantity || 0), 0))
const activeJobs = computed(() => props.maintenanceLogs.filter((log) => log.maintenance_status === 'in_workshop').length)
const monthlyDeductions = computed(() => {
  const monthStart = new Date()
  monthStart.setDate(1)
  monthStart.setHours(0, 0, 0, 0)
  const jobDeductions = props.maintenanceLogs
    .filter((log) => new Date(log.created_at) >= monthStart)
    .reduce((sum, log) => sum + (log.parts_used || []).reduce((count, item) => count + Number(item.quantity || 0), 0), 0)
  const manualDeductions = props.deductions
    .filter((item) => new Date(item.created_at) >= monthStart)
    .reduce((sum, item) => sum + Number(item.quantity || 0), 0)
  return jobDeductions + manualDeductions
})
const lowStockCount = computed(() => props.parts.filter((part) => Number(part.quantity) <= Number(part.low_stock_threshold)).length)
</script>

<template>
  <section class="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4" aria-label="Workshop summary">
    <article class="rounded-lg border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <p class="text-xs font-medium text-af-text-secondary">Total Parts Inventory</p>
      <p class="mt-2 text-xl font-semibold text-af-text-primary">{{ inventoryTotal.toLocaleString() }} items</p>
      <p class="mt-1 text-[11px] text-af-text-muted">{{ parts.length }} SKUs · {{ lowStockCount }} low stock alerts</p>
    </article>
    <article class="rounded-lg border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <p class="text-xs font-medium text-af-text-secondary">Active Job Cards</p>
      <p class="mt-2 text-xl font-semibold text-af-text-primary">{{ activeJobs }} in Progress</p>
      <p class="mt-1 text-[11px] text-af-text-muted">{{ maintenanceLogs.length - activeJobs }} completed / closed</p>
    </article>
    <article class="rounded-lg border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <p class="text-xs font-medium text-af-text-secondary">Parts Deducted (Month)</p>
      <p class="mt-2 text-xl font-semibold text-af-text-primary">{{ monthlyDeductions }} units</p>
      <p class="mt-1 text-[11px] text-af-text-muted">From recorded maintenance jobs</p>
    </article>
    <article class="rounded-lg border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <div class="flex items-center justify-between gap-2">
        <p class="text-xs font-medium text-af-text-secondary">Predictive Service Alerts</p>
        <span class="rounded-full bg-red-100 px-2 py-0.5 text-[9px] font-semibold text-red-800">Critical priority</span>
      </div>
      <p class="mt-2 text-xl font-semibold text-af-text-primary">8 vehicles</p>
      <p class="mt-1 text-[11px] text-af-text-muted">Example preview · connect telemetry for live count</p>
    </article>
  </section>
</template>
