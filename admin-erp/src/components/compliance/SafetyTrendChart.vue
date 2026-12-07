<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  points: { type: Array, default: () => [] },
})
const selectedPoint = ref(null)

const chartPoints = computed(() => {
  if (!props.points.length) return []
  const values = props.points.map((point) => Math.max(0, Math.min(100, point.score)))
  const min = Math.max(0, Math.min(...values) - 8)
  const max = Math.min(100, Math.max(...values) + 8)
  const range = Math.max(1, max - min)
  return values.map((value, index) => ({
    x: props.points.length === 1 ? 150 : 8 + (index / (values.length - 1)) * 284,
    y: 108 - ((value - min) / range) * 92,
    score: value,
    date: props.points[index].date,
  }))
})

const linePath = computed(() =>
  chartPoints.value.map((point, index) => `${index ? 'L' : 'M'} ${point.x} ${point.y}`).join(' '),
)
const areaPath = computed(() =>
  chartPoints.value.length
    ? `${linePath.value} L ${chartPoints.value.at(-1).x} 116 L ${chartPoints.value[0].x} 116 Z`
    : '',
)
const startDate = computed(() => props.points[0]?.date)
const endDate = computed(() => props.points.at(-1)?.date)

function formatDate(value) {
  if (!value) return ''
  return new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric' }).format(new Date(value))
}
</script>

<template>
  <div class="min-w-0">
    <div class="flex items-center justify-between gap-2">
      <h3 class="text-sm font-medium text-af-text-primary">Safety score trend</h3>
      <span class="text-xs text-af-text-muted">Last 90 days</span>
    </div>
    <svg
      v-if="points.length"
      viewBox="0 0 300 130"
      preserveAspectRatio="none"
      class="mt-2 h-28 w-full overflow-visible"
      role="img"
      :aria-label="`Safety score trend with ${points.length} recorded measurements`"
    >
      <defs>
        <linearGradient id="safety-trend-fill" x1="0" x2="0" y1="0" y2="1">
          <stop offset="0%" stop-color="var(--af-accent-primary)" stop-opacity=".2" />
          <stop offset="100%" stop-color="var(--af-accent-primary)" stop-opacity="0" />
        </linearGradient>
      </defs>
      <path d="M 0 24 H 300 M 0 68 H 300 M 0 112 H 300" fill="none" stroke="var(--af-border-subtle)" stroke-dasharray="3 5" />
      <path :d="areaPath" fill="url(#safety-trend-fill)" />
      <path :d="linePath" fill="none" stroke="var(--af-accent-primary)" stroke-linecap="round" stroke-linejoin="round" stroke-width="3" />
      <circle
        v-for="(point, index) in chartPoints"
        :key="`${index}-${point.x}`"
        :cx="point.x"
        :cy="point.y"
        :r="selectedPoint?.date === point.date ? 6 : 4"
        fill="var(--af-accent-primary)"
        class="cursor-pointer outline-none focus-visible:stroke-af-text-primary focus-visible:stroke-[3px]"
        role="button"
        tabindex="0"
        :aria-label="`${formatDate(point.date)}: safety score ${point.score}`"
        @click="selectedPoint = point"
        @keydown.enter.prevent="selectedPoint = point"
        @keydown.space.prevent="selectedPoint = point"
      />
    </svg>
    <div v-else class="mt-2 grid h-28 place-items-center rounded-lg bg-af-bg-subtle px-4 text-center text-xs text-af-text-muted">
      Score history will appear as compliance records are updated.
    </div>
    <div class="mt-1 flex justify-between text-[11px] text-af-text-muted">
      <span>{{ formatDate(startDate) || 'No history' }}</span>
      <span>{{ formatDate(endDate) }}</span>
    </div>
    <p v-if="selectedPoint" class="mt-1 text-xs font-medium text-af-accent-primary" aria-live="polite">
      {{ formatDate(selectedPoint.date) }} · {{ selectedPoint.score }} safety score
    </p>
  </div>
</template>
