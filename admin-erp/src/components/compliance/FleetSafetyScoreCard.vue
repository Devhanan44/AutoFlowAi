<script setup>
import { computed } from 'vue'
import SafetyTrendChart from '@/components/compliance/SafetyTrendChart.vue'

const props = defineProps({
  overview: { type: Object, required: true },
})
const emit = defineEmits(['record-audit'])
const circumference = 2 * Math.PI * 45
const scoreOffset = computed(() => circumference * (1 - Math.min(100, Math.max(0, props.overview.safety_score)) / 100))
const stars = computed(() => Array.from({ length: 5 }, (_, index) => index < Math.round(props.overview.driver_rating)))

const auditLabel = computed(() => {
  if (!props.overview.last_audit_at) return 'No audit recorded'
  const days = Math.max(0, Math.floor((Date.now() - new Date(props.overview.last_audit_at).getTime()) / 86400000))
  return days === 0 ? 'Audited today' : `Last audit: ${days} day${days === 1 ? '' : 's'} ago`
})
</script>

<template>
  <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-sm">
    <h2 class="text-base font-semibold text-af-text-primary">Overall Fleet Safety Score</h2>
    <div class="mt-4 grid gap-5 sm:grid-cols-[auto_minmax(0,1fr)] sm:items-center">
      <div class="flex items-center gap-5 sm:block">
        <div class="relative h-28 w-28 shrink-0">
          <svg viewBox="0 0 112 112" class="h-full w-full -rotate-90" role="img" :aria-label="`Fleet safety score ${overview.safety_score}%`">
            <circle cx="56" cy="56" r="45" fill="none" stroke="var(--af-bg-subtle)" stroke-width="9" />
            <circle
              cx="56"
              cy="56"
              r="45"
              fill="none"
              stroke="var(--af-accent-success)"
              stroke-width="9"
              stroke-linecap="round"
              :stroke-dasharray="circumference"
              :stroke-dashoffset="scoreOffset"
            />
          </svg>
          <span class="absolute inset-0 grid place-items-center text-2xl font-semibold tabular-nums text-af-text-primary">{{ overview.safety_score }}%</span>
        </div>
        <div>
          <p class="text-xs font-medium text-af-text-muted">Driver rating</p>
          <div class="mt-1 flex items-center gap-2">
            <span class="flex text-lg leading-none text-af-accent-premium" :aria-label="`${overview.driver_rating} out of 5 stars`">
              <span v-for="(filled, index) in stars" :key="index" :class="filled ? '' : 'text-af-border-strong'" aria-hidden="true">★</span>
            </span>
            <span class="text-sm font-semibold tabular-nums text-af-text-primary">{{ overview.driver_rating }}<span class="font-normal text-af-text-muted">/5</span></span>
          </div>
          <p class="mt-1 text-xs text-af-text-muted">Rating follows the current fleet safety score</p>
        </div>
      </div>
      <SafetyTrendChart :points="overview.trend" />
    </div>
    <div class="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-af-border-subtle pt-3">
      <span class="flex items-center gap-2 text-sm text-af-text-secondary">
        <span class="h-2 w-2 rounded-full bg-af-accent-success"></span>
        {{ auditLabel }}
      </span>
      <button
        type="button"
        class="text-sm font-medium text-af-accent-primary hover:underline"
        @click="emit('record-audit')"
      >
        Record audit
      </button>
    </div>
    <p class="mt-2 text-[11px] leading-5 text-af-text-muted">
      Score deducts 5 points per open critical alert, 2 per open warning, and 2 per overdue renewal.
    </p>
  </article>
</template>
