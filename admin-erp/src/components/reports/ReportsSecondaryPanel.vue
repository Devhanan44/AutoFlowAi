<script setup>
defineProps({
  activeTab: { type: String, required: true },
  b2bContracts: { type: Array, required: true },
  segmentBreakdown: { type: Object, required: true },
  vehicleYields: { type: Array, required: true },
  tollChallanLedger: { type: Array, required: true },
  scheduledReports: { type: Array, required: true },
  complianceReports: { type: Array, required: true },
})

defineEmits(['toggle-schedule', 'remove-schedule', 'open-schedule', 'export-item'])

function formatPkr(amount) {
  return `PKR ${Number(amount || 0).toLocaleString('en-PK')}`
}

function statusPillClass(status) {
  if (['Completed', 'Approved', 'On Trip', 'Active'].includes(status)) {
    return 'bg-af-accent-success-soft text-status-success'
  }
  if (['Pending', 'Paused'].includes(status)) {
    return 'bg-af-accent-warning-soft text-status-warning'
  }
  if (status === 'Inactive') return 'bg-af-bg-subtle text-af-text-muted'
  return 'bg-af-accent-danger-soft text-status-danger'
}
</script>

<template>
  <section v-if="activeTab === 'b2b-vs-retail'" class="reports-secondary-split">
    <article class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
      <div class="flex items-center justify-between border-b border-af-border-subtle px-5 py-4">
        <h2 class="text-sm font-semibold text-af-text-primary">B2B Corporate Lease Accounts</h2>
        <span class="text-xs text-af-text-muted">{{ b2bContracts.filter((contract) => contract.contractStatus === 'Active').length }} active contracts</span>
      </div>
      <div class="overflow-x-auto">
        <table class="w-full min-w-[540px] border-collapse text-left text-xs">
          <thead class="bg-af-bg-subtle/80 text-[11px] font-medium text-af-text-secondary">
            <tr class="border-b border-af-border-subtle">
              <th class="px-4 py-2.5">Corporate Client</th>
              <th class="px-3 py-2.5">Fleet Size</th>
              <th class="px-3 py-2.5">Period Booking Value</th>
              <th class="px-3 py-2.5">Utilization</th>
              <th class="px-4 py-2.5">Contract Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="contract in b2bContracts" :key="contract.id" class="border-b border-af-border-subtle last:border-b-0">
              <td class="px-4 py-3 font-medium text-af-text-primary">{{ contract.client }}</td>
              <td class="px-3 py-3 tabular-nums text-af-text-secondary">{{ contract.vehicles }} vehicles</td>
              <td class="px-3 py-3 font-medium tabular-nums text-af-text-primary">{{ formatPkr(contract.periodBilling) }}</td>
              <td class="px-3 py-3 tabular-nums text-af-text-secondary">{{ contract.utilization }}%</td>
              <td class="px-4 py-3">
                <span class="inline-flex rounded-full px-2.5 py-0.5 text-[11px] font-medium" :class="statusPillClass(contract.contractStatus)">
                  {{ contract.contractStatus }}
                </span>
              </td>
            </tr>
            <tr v-if="!b2bContracts.length">
              <td colspan="5" class="px-4 py-8 text-center text-xs text-af-text-muted">No corporate contracts are recorded.</td>
            </tr>
          </tbody>
        </table>
      </div>
    </article>

    <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-sm">
      <h2 class="text-sm font-semibold text-af-text-primary">Booking Value by Segment</h2>
      <p class="mt-1 text-[11px] text-af-text-muted">Recorded booking totals by type in the selected period.</p>
      <div v-if="segmentBreakdown.segments.length" class="mt-4 space-y-4 text-xs">
        <div v-for="segment in segmentBreakdown.segments" :key="segment.id" class="rounded-lg border border-af-border-subtle bg-af-bg-subtle/50 p-3.5">
          <div class="flex items-center justify-between">
            <span class="font-medium text-af-text-primary">{{ segment.label }}</span>
            <span class="font-semibold text-af-accent-primary">{{ segment.percent }}% share</span>
          </div>
          <div class="mt-2 h-2 overflow-hidden rounded-full bg-af-bg-subtle">
            <div class="h-full rounded-full bg-af-accent-primary-strong" :style="{ width: `${segment.percent}%` }"></div>
          </div>
          <p class="mt-2 text-[11px] text-af-text-muted">{{ formatPkr(segment.amount) }} recorded</p>
        </div>
      </div>
      <p v-else class="mt-4 rounded-lg bg-af-bg-subtle px-3 py-5 text-center text-xs text-af-text-muted">No segment revenue is recorded for this period.</p>
    </article>
  </section>

  <section v-else-if="activeTab === 'roi-depreciation'" class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <div class="flex items-center justify-between border-b border-af-border-subtle px-5 py-4">
      <div>
        <h2 class="text-sm font-semibold text-af-text-primary">Vehicle ROI &amp; Depreciation</h2>
        <p class="mt-1 text-[11px] text-af-text-muted">Acquisition cost and depreciation are unavailable until recorded; no estimates are substituted.</p>
      </div>
      <span class="text-xs text-af-text-muted">{{ vehicleYields.length }} vehicles</span>
    </div>
    <div class="overflow-x-auto">
      <table class="w-full min-w-[720px] border-collapse text-left text-xs">
        <thead class="bg-af-bg-subtle/80 text-[11px] font-medium text-af-text-secondary">
          <tr class="border-b border-af-border-subtle">
            <th class="px-4 py-2.5">Vehicle / Plate</th>
            <th class="px-3 py-2.5">Category</th>
            <th class="px-3 py-2.5">Acquisition Cost</th>
            <th class="px-3 py-2.5">Depreciation Rate</th>
            <th class="px-3 py-2.5">After Recorded Costs</th>
            <th class="px-4 py-2.5">Annualized ROI</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="veh in vehicleYields" :key="veh.id" class="border-b border-af-border-subtle last:border-b-0">
            <td class="px-4 py-3 font-medium text-af-text-primary">{{ veh.vehicle }} ({{ veh.plate }})</td>
            <td class="px-3 py-3 text-af-text-secondary">{{ veh.category }}</td>
            <td class="px-3 py-3 tabular-nums text-af-text-secondary">{{ veh.purchaseCost == null ? 'Not recorded' : formatPkr(veh.purchaseCost) }}</td>
            <td class="px-3 py-3 tabular-nums text-status-warning">{{ veh.depreciationRate == null ? 'Not recorded' : `${veh.depreciationRate}% / yr` }}</td>
            <td class="px-3 py-3 font-medium tabular-nums text-af-text-primary">{{ formatPkr(veh.netProfit) }}</td>
            <td class="px-4 py-3">
              <span
                class="inline-flex rounded-full px-2.5 py-0.5 text-[11px] font-semibold"
                :class="veh.annualRoi == null ? 'bg-af-bg-subtle text-af-text-muted' : 'bg-af-accent-success-soft text-status-success'"
              >
                {{ veh.annualRoi == null ? '—' : `${veh.annualRoi}%` }}
              </span>
            </td>
          </tr>
          <tr v-if="!vehicleYields.length">
            <td colspan="6" class="px-4 py-8 text-center text-xs text-af-text-muted">No vehicles are recorded.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>

  <section v-else-if="activeTab === 'tolls-challans'" class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <div class="flex items-center justify-between border-b border-af-border-subtle px-5 py-4">
      <h2 class="text-sm font-semibold text-af-text-primary">M-Tag Tolls &amp; E-Challan Ledger</h2>
      <button
        type="button"
        class="rounded-md bg-af-accent-danger-soft px-2.5 py-1 text-[11px] font-semibold text-status-danger transition hover:opacity-85"
        @click="$emit('export-item', { reportId: 'mtag-toll-challan', format: 'PDF' })"
      >
        Export Audit PDF
      </button>
    </div>
    <div class="overflow-x-auto">
      <table class="w-full min-w-[680px] border-collapse text-left text-xs">
        <thead class="bg-af-bg-subtle/80 text-[11px] font-medium text-af-text-secondary">
          <tr class="border-b border-af-border-subtle">
            <th class="px-4 py-2.5">Date</th>
            <th class="px-3 py-2.5">Vehicle / Plate</th>
            <th class="px-3 py-2.5">Corridor / Zone</th>
            <th class="px-3 py-2.5">Charge Type</th>
            <th class="px-3 py-2.5">Amount</th>
            <th class="px-4 py-2.5">Booking Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="entry in tollChallanLedger" :key="entry.id" class="border-b border-af-border-subtle last:border-b-0">
            <td class="px-4 py-3 tabular-nums text-af-text-secondary">{{ entry.date }}</td>
            <td class="px-3 py-3 font-medium text-af-text-primary">{{ entry.vehicle }}</td>
            <td class="px-3 py-3 text-af-text-secondary">{{ entry.corridor }}</td>
            <td class="px-3 py-3 text-af-text-primary">{{ entry.category }}</td>
            <td class="px-3 py-3 font-medium tabular-nums text-af-text-primary">{{ formatPkr(entry.amount) }}</td>
            <td class="px-4 py-3">
              <span class="inline-flex rounded-full px-2.5 py-0.5 text-[11px] font-medium" :class="statusPillClass(entry.status)">
                {{ entry.status }}
              </span>
            </td>
          </tr>
          <tr v-if="!tollChallanLedger.length">
            <td colspan="6" class="px-4 py-8 text-center text-xs text-af-text-muted">No toll or challan charges are recorded for this period.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>

  <section v-else-if="activeTab === 'scheduled-tax'" class="reports-secondary-split">
    <article class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
      <div class="flex items-center justify-between border-b border-af-border-subtle px-5 py-4">
        <h2 class="text-sm font-semibold text-af-text-primary">Saved Report Schedules</h2>
        <button
          type="button"
          class="rounded-lg bg-af-accent-primary px-3 py-1.5 text-xs font-semibold text-af-text-inverse transition hover:bg-af-accent-primary-strong"
          @click="$emit('open-schedule')"
        >
          + New Schedule
        </button>
      </div>
      <p class="px-5 py-2 text-[11px] text-af-text-muted">Schedule settings are stored; automated email delivery is not configured.</p>
      <div class="divide-y divide-af-border-subtle">
        <div v-for="job in scheduledReports" :key="job.id" class="flex flex-wrap items-center justify-between gap-3 px-5 py-3.5 text-xs">
          <div class="min-w-0">
            <p class="font-semibold text-af-text-primary">{{ job.title }}</p>
            <p class="mt-0.5 text-[11px] text-af-text-muted">
              {{ job.frequency }} · {{ job.recipient }} · Next: {{ job.nextRun }}
            </p>
          </div>
          <div class="flex items-center gap-2">
            <span
              class="rounded px-2 py-0.5 text-[10px] font-semibold"
              :class="job.format === 'PDF' ? 'bg-af-accent-danger-soft text-status-danger' : 'bg-af-accent-success-soft text-status-success'"
            >
              {{ job.format }}
            </span>
            <button
              type="button"
              class="rounded-full px-2.5 py-0.5 text-[11px] font-medium transition"
              :class="statusPillClass(job.active ? 'Active' : 'Paused')"
              @click="$emit('toggle-schedule', job.id)"
            >
              {{ job.active ? 'Active' : 'Paused' }}
            </button>
            <button
              type="button"
              class="rounded border border-af-border-subtle px-2 py-1 text-[11px] text-af-text-muted hover:bg-af-bg-subtle hover:text-status-danger"
              @click="$emit('remove-schedule', job.id)"
            >
              Remove
            </button>
          </div>
        </div>
        <p v-if="!scheduledReports.length" class="px-5 py-8 text-center text-xs text-af-text-muted">No report schedules have been saved.</p>
      </div>
    </article>

    <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-sm">
      <h2 class="text-sm font-semibold text-af-text-primary">Compliance &amp; Booking Reports</h2>
      <ul class="mt-4 space-y-2.5">
        <li v-for="doc in complianceReports" :key="doc.id" class="flex items-center justify-between gap-2 rounded-lg border border-af-border-subtle px-3.5 py-2.5 text-xs">
          <span class="truncate font-medium text-af-text-primary">{{ doc.title }}</span>
          <div class="flex shrink-0 items-center gap-1.5">
            <button
              v-for="fmt in doc.formats"
              :key="fmt"
              type="button"
              class="rounded px-2 py-0.5 text-[10px] font-semibold"
              :class="fmt === 'PDF' ? 'bg-af-accent-danger-soft text-status-danger' : 'bg-af-accent-success-soft text-status-success'"
              @click="$emit('export-item', { reportId: doc.id, format: fmt })"
            >
              {{ fmt }}
            </button>
          </div>
        </li>
      </ul>
    </article>
  </section>
</template>

<style scoped>
.reports-secondary-split {
  display: grid;
  gap: 1rem;
  grid-template-columns: minmax(0, 1fr);
}

@media (min-width: 1024px) {
  .reports-secondary-split {
    grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr);
  }
}
</style>
