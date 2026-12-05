<script setup>
import { computed } from 'vue'

const props = defineProps({ status: { type: [String, Boolean], default: 'unknown' } })
const normalized = computed(() => String(props.status).toLowerCase().replaceAll(' ', '_'))
const classes = computed(() => {
  if (['on_trip', 'active', 'live', 'approved'].includes(normalized.value)) {
    return 'bg-af-accent-success/10 text-af-accent-success'
  }
  if (['pending', 'warning', 'maintenance'].includes(normalized.value)) {
    return 'bg-af-accent-warning/10 text-af-accent-warning'
  }
  if (['breach', 'critical', 'cancelled', 'outside_zone'].includes(normalized.value)) {
    return 'bg-af-accent-danger/10 text-af-accent-danger'
  }
  if (['idle', 'info', 'within_zone'].includes(normalized.value)) {
    return 'bg-af-accent-primary/10 text-af-accent-primary'
  }
  return 'bg-af-border-subtle text-af-text-muted'
})
</script>

<template>
  <span class="inline-flex items-center gap-1.5 rounded-full px-2 py-1 text-[9px] font-medium" :class="classes">
    <span class="h-1.5 w-1.5 rounded-full bg-current"></span>
    {{ String(status).replaceAll('_', ' ') }}
  </span>
</template>
