<script setup>
import { computed } from 'vue'

const props = defineProps({
  activeTab: { type: String, required: true },
  maintenanceLogs: { type: Array, default: () => [] },
  parts: { type: Array, default: () => [] },
  staff: { type: Array, default: () => [] },
})
defineEmits(['new-job', 'restock'])
const activeJobs = computed(() => props.maintenanceLogs.filter((job) => job.maintenance_status === 'in_workshop'))

const servicePreviews = [
  { vehicle: 'Toyota Prado · LEA-24-901', odometer: '89,450 km', service: 'Engine oil & filter change', due: 'Due in 550 km', priority: 'Critical' },
  { vehicle: 'Suzuki Cultus · ISL-22-410', odometer: '124,200 km', service: 'Front brake pad inspection', due: 'Due in 800 km', priority: 'Upcoming' },
  { vehicle: 'Toyota Corolla · LHR-19-402', odometer: '98,100 km', service: 'Tyre rotation & balance', due: 'Due in 1,200 km', priority: 'Upcoming' },
]
</script>

<template>
  <section class="rounded-lg border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
    <template v-if="activeTab === 'jobs'">
      <div class="mb-4 flex items-center justify-between gap-3">
        <div><h2 class="text-sm font-semibold text-af-text-primary">Active Maintenance Jobs</h2><p class="mt-1 text-xs text-af-text-muted">Workshop job cards and assigned service work.</p></div>
        <button type="button" class="rounded-md bg-af-accent-primary px-3 py-2 text-xs font-semibold text-white" @click="$emit('new-job')">＋ New Job Card</button>
      </div>
      <div v-if="activeJobs.length" class="overflow-x-auto">
        <table class="w-full min-w-[600px] text-left text-xs">
          <thead class="border-b border-af-border-subtle text-af-text-muted"><tr><th class="px-2 py-2">Job Card</th><th class="px-2 py-2">Vehicle</th><th class="px-2 py-2">Service</th><th class="px-2 py-2">Parts Used</th><th class="px-2 py-2">Status</th></tr></thead>
          <tbody><tr v-for="job in activeJobs" :key="job.id" class="border-b border-af-border-subtle/70 last:border-0"><td class="px-2 py-3 font-medium text-af-text-primary">AF-{{ job.id }}</td><td class="px-2 py-3 text-af-text-secondary">Vehicle {{ job.vehicle_id }}</td><td class="px-2 py-3 text-af-text-secondary">{{ job.description }}</td><td class="px-2 py-3 text-af-text-secondary">{{ (job.parts_used || []).reduce((total, row) => total + Number(row.quantity), 0) }} units</td><td class="px-2 py-3"><span class="rounded-full bg-amber-100 px-2 py-1 text-[10px] text-amber-900">{{ job.maintenance_status.replaceAll('_', ' ') }}</span></td></tr></tbody>
        </table>
      </div>
      <p v-else class="rounded-md bg-af-bg-subtle px-4 py-8 text-center text-xs text-af-text-muted">No job cards have been recorded yet.</p>
    </template>

    <template v-else-if="activeTab === 'alerts'">
      <div class="mb-4"><h2 class="text-sm font-semibold text-af-text-primary">Predictive Alerts &amp; Odometer</h2><p class="mt-1 text-xs text-af-text-muted">Example service schedule entries. Connect odometer telemetry to calculate live due distances.</p></div>
      <div class="grid gap-3 lg:grid-cols-3">
        <article v-for="item in servicePreviews" :key="item.vehicle" class="rounded-md border border-af-border-subtle bg-af-bg-subtle/60 p-3">
          <span class="rounded-full px-2 py-1 text-[9px] font-semibold" :class="item.priority === 'Critical' ? 'bg-red-100 text-red-800' : 'bg-amber-100 text-amber-900'">{{ item.priority }}</span>
          <h3 class="mt-3 text-xs font-semibold text-af-text-primary">{{ item.vehicle }}</h3>
          <p class="mt-1 text-[11px] text-af-text-secondary">{{ item.odometer }} · {{ item.service }}</p>
          <p class="mt-2 text-[11px] font-medium text-blue-800">{{ item.due }}</p>
        </article>
      </div>
    </template>

    <template v-else-if="activeTab === 'reorders'">
      <div class="mb-4"><h2 class="text-sm font-semibold text-af-text-primary">Purchase &amp; Reorder Logs</h2><p class="mt-1 text-xs text-af-text-muted">Parts that have reached or fallen below their minimum stock threshold.</p></div>
      <div v-if="parts.filter((part) => Number(part.quantity) <= Number(part.low_stock_threshold)).length" class="divide-y divide-af-border-subtle">
        <div v-for="part in parts.filter((item) => Number(item.quantity) <= Number(item.low_stock_threshold))" :key="part.id" class="flex flex-wrap items-center justify-between gap-3 py-3">
          <div><p class="text-xs font-semibold text-af-text-primary">{{ part.sku }} · {{ part.name }}</p><p class="mt-1 text-[11px] text-af-text-muted">{{ part.quantity }} available · minimum {{ part.low_stock_threshold }}</p></div>
          <button type="button" class="rounded-md border border-af-border-strong px-3 py-1.5 text-xs font-medium text-blue-800 hover:bg-blue-50" @click="$emit('restock', part)">Restock</button>
        </div>
      </div>
      <p v-else class="rounded-md bg-af-bg-subtle px-4 py-8 text-center text-xs text-af-text-muted">No parts currently require reorder.</p>
    </template>

    <template v-else>
      <div class="mb-4"><h2 class="text-sm font-semibold text-af-text-primary">Mechanic Roster &amp; Duties</h2><p class="mt-1 text-xs text-af-text-muted">Active workshop staff and current duty assignments.</p></div>
      <div v-if="staff.filter((item) => /mechanic|workshop/i.test(item.role_type)).length" class="grid gap-2 sm:grid-cols-2 xl:grid-cols-3">
        <article v-for="member in staff.filter((item) => /mechanic|workshop/i.test(item.role_type))" :key="member.id" class="rounded-md border border-af-border-subtle p-3">
          <p class="text-xs font-semibold text-af-text-primary">{{ member.full_name }}</p>
          <p class="mt-1 text-[11px] capitalize text-af-text-secondary">{{ member.role_type }} · {{ member.shift_name || 'Shift unassigned' }}</p>
          <p class="mt-2 inline-flex rounded-full bg-blue-50 px-2 py-1 text-[10px] capitalize text-blue-800">{{ member.status.replaceAll('-', ' ') }}</p>
        </article>
      </div>
      <p v-else class="rounded-md bg-af-bg-subtle px-4 py-8 text-center text-xs text-af-text-muted">No active workshop mechanics are on the roster.</p>
    </template>
  </section>
</template>
