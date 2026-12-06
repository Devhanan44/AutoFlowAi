<script setup>
import { computed } from 'vue'

const props = defineProps({
  model: { type: Object, required: true },
  copy: { type: Object, required: true },
})

const gauges = computed(() => [
  {
    id: 'active',
    label: props.copy.activeLabel,
    value: props.model.activePercent,
    center: `${props.model.activeCount}/${props.model.fleetCount}`,
  },
  {
    id: 'compliance',
    label: props.copy.passLabel,
    value: props.model.passPercent,
    center: `${props.model.passPercent}%`,
  },
])
const circumference = 2 * Math.PI * 31
</script>

<template>
  <article class="rounded-xl border border-af-border-subtle bg-af-bg-surface p-5 shadow-sm">
    <h2 class="text-sm font-semibold text-af-text-primary">{{ copy.title }}</h2>
    <div class="mt-5 grid grid-cols-2 gap-3">
      <div v-for="gauge in gauges" :key="gauge.id" class="flex flex-col items-center">
        <div class="relative h-20 w-20">
          <svg viewBox="0 0 80 80" class="h-full w-full -rotate-90" role="img" :aria-label="`${gauge.label}: ${gauge.value}%`">
            <circle cx="40" cy="40" r="31" fill="none" stroke="var(--af-bg-subtle)" stroke-width="6" />
            <circle
              cx="40"
              cy="40"
              r="31"
              fill="none"
              stroke="var(--af-accent-primary)"
              stroke-width="6"
              stroke-linecap="round"
              :stroke-dasharray="`${(Math.max(0, Math.min(100, gauge.value)) / 100) * circumference} ${circumference}`"
            />
          </svg>
          <span class="absolute inset-0 grid place-items-center text-base font-semibold tabular-nums text-af-text-primary">{{ gauge.center }}</span>
        </div>
        <span class="mt-2 text-center text-xs text-af-text-secondary">{{ gauge.label }}</span>
      </div>
    </div>
    <div class="mt-4 flex items-center justify-between border-t border-af-border-subtle pt-3">
      <span class="text-sm font-medium text-af-text-primary">{{ copy.reportingLabel }}</span>
      <span class="flex items-center gap-2 text-sm font-semibold tabular-nums text-af-text-primary">
        {{ model.reportingPercent }}%
        <span class="grid h-6 w-6 place-items-center rounded-full bg-af-accent-success-soft text-af-accent-success" aria-hidden="true">✓</span>
      </span>
    </div>
  </article>
</template>
