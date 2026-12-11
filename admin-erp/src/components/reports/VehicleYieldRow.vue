<script setup>
import { computed } from 'vue'

const props = defineProps({
  item: { type: Object, required: true },
})

const statusClasses = computed(() => {
  if (props.item.status === 'Available') {
    return 'bg-af-accent-success-soft text-status-success'
  }
  if (props.item.status === 'On Trip') {
    return 'bg-af-accent-primary-soft text-af-accent-primary'
  }
  if (props.item.status === 'Maintenance') {
    return 'bg-af-accent-warning-soft text-status-warning'
  }
  return 'bg-af-bg-subtle text-af-text-muted'
})

function formatPkr(amount) {
  return `PKR ${Number(amount || 0).toLocaleString('en-PK')}`
}
</script>

<template>
  <tr class="border-b border-af-border-subtle text-xs transition-colors last:border-b-0 hover:bg-af-bg-subtle/60">
    <td class="whitespace-nowrap px-4 py-3 font-medium text-af-text-primary">
      {{ item.vehicle }} <span class="text-af-text-secondary">({{ item.plate }})</span>
    </td>
    <td class="whitespace-nowrap px-3 py-3 text-af-text-secondary">{{ item.category }}</td>
    <td class="whitespace-nowrap px-3 py-3 tabular-nums text-af-text-secondary">{{ item.trips }}</td>
    <td class="whitespace-nowrap px-3 py-3 font-medium tabular-nums text-af-text-primary">{{ item.utilization }}%</td>
    <td class="whitespace-nowrap px-3 py-3 tabular-nums text-af-text-primary">{{ formatPkr(item.grossRevenue) }}</td>
    <td class="whitespace-nowrap px-3 py-3 font-medium tabular-nums text-af-text-primary">{{ formatPkr(item.netProfit) }}</td>
    <td class="whitespace-nowrap px-4 py-3">
      <span class="inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-[11px] font-medium" :class="statusClasses">
        <span class="h-1.5 w-1.5 rounded-full bg-current"></span>
        {{ item.status }}
      </span>
    </td>
  </tr>
</template>
