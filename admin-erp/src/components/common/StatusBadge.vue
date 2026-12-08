<script setup>
import { computed } from 'vue'

const props = defineProps({ status: { type: [String, Boolean], default: 'unknown' } })
const normalized = computed(() => String(props.status).toLowerCase().replaceAll(' ', '_'))
const classes = computed(() => {
  if (['on_trip', 'in_operation', 'active', 'live', 'approved', 'operational', 'available', 'in_field'].includes(normalized.value)) {
    return 'bg-af-status-operational/10 text-af-status-operational'
  }
  if (['pending', 'warning', 'maintenance'].includes(normalized.value)) {
    return 'bg-af-status-maintenance/10 text-af-status-maintenance'
  }
  if (['breach', 'critical', 'cancelled', 'outside_zone', 'inactive'].includes(normalized.value)) {
    return 'bg-af-accent-danger/10 text-af-accent-danger'
  }
  if (['idle', 'info', 'within_zone'].includes(normalized.value)) {
    return 'bg-af-accent-primary/10 text-af-accent-primary'
  }
  return 'bg-af-status-inactive/10 text-af-status-inactive'
})
</script>

<template>
  <span class="inline-flex items-center gap-1.5 rounded-full px-2 py-1 text-[9px] font-medium" :class="classes">
    <span class="h-1.5 w-1.5 rounded-full bg-current"></span>
    {{ String(status).replaceAll('_', ' ') }}
  </span>
</template>
