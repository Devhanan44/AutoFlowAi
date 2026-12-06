<script setup>
import { computed } from 'vue'

const props = defineProps({
  model: { type: Object, required: true },
  copy: { type: Object, required: true },
})

const circumference = 2 * Math.PI * 48
const segments = computed(() => {
  let offset = 0
  return props.model.segments.map((segment) => {
    const length = (Math.max(0, Math.min(100, Number(segment.value) || 0)) / 100) * circumference
    const result = { ...segment, length, offset }
    offset += length
    return result
  })
})
const sparkline = computed(() => {
  const values = props.model.trend ?? []
  if (!values.length) return ''
  const min = Math.min(...values)
  const range = Math.max(1, Math.max(...values) - min)
  return values.map((value, index) =>
    `${(index / Math.max(1, values.length - 1)) * 160},${36 - ((value - min) / range) * 28}`,
  ).join(' ')
})
</script>

<template>
  <article class="rounded-xl border border-af-border-subtle bg-af-bg-surface p-5 shadow-sm">
    <h2 class="text-sm font-semibold text-af-text-primary">{{ copy.title }}</h2>
    <div class="mt-4 grid grid-cols-[minmax(120px,0.95fr)_minmax(0,1.05fr)] items-center gap-3">
      <div class="relative mx-auto aspect-square w-full max-w-36">
        <svg viewBox="0 0 120 120" class="h-full w-full -rotate-90" role="img" :aria-label="copy.title">
          <circle cx="60" cy="60" r="48" fill="none" stroke="var(--af-bg-subtle)" stroke-width="10" />
          <circle
            v-for="segment in segments"
            :key="segment.id"
            cx="60"
            cy="60"
            r="48"
            fill="none"
            :stroke="segment.color"
            stroke-width="10"
            :stroke-dasharray="`${segment.length} ${circumference - segment.length}`"
            :stroke-dashoffset="-segment.offset"
          />
        </svg>
        <div class="absolute inset-0 flex flex-col items-center justify-center text-center">
          <span class="text-3xl font-semibold leading-none text-af-text-primary">{{ model.total }}</span>
          <span class="mt-1 text-[11px] text-af-text-secondary">{{ copy.centerLabel }}</span>
        </div>
      </div>
      <div class="min-w-0">
        <div class="space-y-2">
          <div v-for="segment in model.segments" :key="segment.id" class="flex items-center justify-between gap-2 text-xs">
            <span class="flex min-w-0 items-center gap-2 text-af-text-secondary">
              <span class="h-2.5 w-2.5 shrink-0 rounded-full" :style="{ backgroundColor: segment.color }"></span>
              <span class="truncate">{{ segment.label }}</span>
            </span>
            <span class="font-medium tabular-nums text-af-text-primary">{{ segment.value }}%</span>
          </div>
        </div>
        <div class="mt-3 border-t border-af-border-subtle pt-2">
          <svg viewBox="0 0 160 40" class="h-9 w-full" role="img" :aria-label="copy.trendLabel">
            <polyline :points="sparkline" fill="none" stroke="var(--af-accent-primary)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
          <p class="mt-1 text-right text-[9px] text-af-text-muted">{{ copy.trendLabel }}</p>
        </div>
      </div>
    </div>
  </article>
</template>
