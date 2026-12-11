<script setup>
import { computed } from 'vue'
import StatusBadge from '@/components/common/StatusBadge.vue'

const props = defineProps({
  vehicle: { type: Object, default: null },
})
const statusLabel = computed(() => {
  if (!props.vehicle) return ''
  if (props.vehicle.hasAlert) return 'Alert'
  return String(props.vehicle.status || 'unknown').replaceAll('_', ' ')
})
</script>

<template>
  <div v-if="vehicle" class="pointer-events-none absolute left-3 top-3 z-[500] w-60 rounded-lg border border-af-border-subtle bg-af-bg-card/95 p-3 shadow-lg backdrop-blur-sm">
    <div class="flex items-start justify-between gap-2">
      <div class="min-w-0">
        <p class="truncate text-xs font-semibold text-af-text-primary">{{ vehicle.plate_number || 'Vehicle' }}</p>
        <p class="mt-0.5 truncate text-[11px] text-af-text-muted">{{ vehicle.model || vehicle.name }}</p>
      </div>
      <StatusBadge :status="statusLabel" />
    </div>
    <p class="mt-2 text-[11px] text-af-text-secondary">{{ vehicle.location || 'Location unavailable' }}</p>
    <p class="mt-1 text-[11px] text-af-text-secondary">Speed: {{ vehicle.speed_kmh == null ? '—' : `${vehicle.speed_kmh} km/h` }}</p>
  </div>
</template>
