<script setup>
defineProps({ payroll: { type: Array, default: () => [] } })
defineEmits(['download'])

function currency(amount) {
  return new Intl.NumberFormat('en-PK', { maximumFractionDigits: 0 }).format(Number(amount || 0))
}
</script>

<template>
  <section class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <header class="flex items-center justify-between border-b border-af-border-subtle px-4 py-4 sm:px-5">
      <div><h2 class="text-base font-semibold text-af-text-primary">Monthly payroll &amp; trip bonuses</h2><p class="mt-1 text-xs text-af-text-muted">Generated salary history and completed trip bonuses</p></div>
      <span class="rounded-full bg-af-bg-subtle px-2.5 py-1 text-xs font-medium text-af-text-secondary">{{ payroll.length }} slips</span>
    </header>
    <div class="overflow-x-auto">
      <table class="w-full min-w-[700px] text-left text-xs">
        <thead class="bg-af-bg-subtle font-semibold text-af-text-secondary"><tr><th class="px-4 py-3">Staff</th><th class="px-3 py-3">Month</th><th class="px-3 py-3">Trips</th><th class="px-3 py-3">Base salary</th><th class="px-3 py-3">Trip bonus</th><th class="px-4 py-3 text-right">Gross pay / PDF</th></tr></thead>
        <tbody class="divide-y divide-af-border-subtle">
          <tr v-for="record in payroll" :key="record.id">
            <td class="px-4 py-3 font-medium text-af-text-primary">{{ record.employee_name }}</td><td class="px-3 py-3 text-af-text-secondary">{{ record.month }}</td><td class="px-3 py-3 text-af-text-secondary">{{ record.completed_trips }}</td><td class="px-3 py-3 text-af-text-secondary">PKR {{ currency(record.base_pay_pkr) }}</td><td class="px-3 py-3 text-af-text-secondary">PKR {{ currency(record.trip_bonus_pkr) }}</td>
            <td class="px-4 py-3 text-right"><span class="mr-3 font-semibold text-af-text-primary">PKR {{ currency(record.gross_pay_pkr) }}</span><button type="button" class="rounded-md border border-af-border-subtle px-2.5 py-1.5 font-medium text-af-accent-primary hover:bg-af-accent-primary-soft" @click="$emit('download', record)">Download PDF</button></td>
          </tr>
          <tr v-if="!payroll.length"><td colspan="6" class="px-4 py-8 text-center text-sm text-af-text-muted">No salary slips have been generated yet.</td></tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
