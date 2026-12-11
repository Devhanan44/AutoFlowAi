<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  breakdown: { type: Object, required: true },
})

const activeSegmentId = ref(null)

const radius = 54
const circumference = 2 * Math.PI * radius
const gapSize = 3

const computedSegments = computed(() => {
  let offset = 0
  const list = props.breakdown.segments || []
  const positiveCount = list.filter((s) => Number(s.percent) > 0).length
  return list.map((seg) => {
    const pct = Math.max(0, Number(seg.percent) || 0)
    const rawLength = (pct / 100) * circumference
    const length = pct > 0 ? Math.max(0, rawLength - (positiveCount > 1 ? gapSize : 0)) : 0
    const result = {
      ...seg,
      length,
      offset,
      strokeColor:
        seg.id === 'retail'
          ? 'var(--af-accent-primary-strong)'
          : seg.id === 'b2b'
            ? 'var(--accent-primary)'
            : 'var(--status-warning)',
    }
    offset += rawLength
    return result
  })
})

const activeSegment = computed(() =>
  computedSegments.value.find((seg) => seg.id === activeSegmentId.value) || null,
)
</script>

<template>
  <article class="flex flex-col rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-sm">
    <div class="flex items-center justify-between gap-2">
      <h2 class="text-sm font-semibold text-af-text-primary">Booking Value by Segment</h2>
      <span v-if="activeSegment" class="text-[11px] font-medium text-af-text-secondary">
        PKR {{ activeSegment.amount.toLocaleString('en-PK') }}
      </span>
    </div>

    <div class="mx-auto mt-3 flex w-full flex-1 flex-col items-center justify-center" style="max-width: 340px;">
      <div class="relative flex w-full items-center justify-center" style="height: 210px;">
        <svg
          width="176"
          height="176"
          viewBox="0 0 160 160"
          class="-rotate-90 overflow-visible"
          style="width: 176px; height: 176px;"
          role="img"
          aria-label="Booking value by segment donut chart"
        >
          <circle
            cx="80"
            cy="80"
            :r="radius"
            fill="none"
            stroke="var(--af-bg-subtle)"
            stroke-width="22"
          />
          <circle
            v-for="seg in computedSegments"
            :key="seg.id"
            cx="80"
            cy="80"
            :r="radius"
            fill="none"
            :stroke="seg.strokeColor"
            stroke-width="22"
            :stroke-dasharray="`${seg.length} ${circumference - seg.length}`"
            :stroke-dashoffset="-seg.offset"
            class="cursor-pointer transition-opacity duration-150"
            :opacity="activeSegmentId === null || activeSegmentId === seg.id ? 1 : 0.45"
            @mouseenter="activeSegmentId = seg.id"
            @mouseleave="activeSegmentId = null"
          />
        </svg>

        <div class="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center">
          <span class="text-base font-bold tracking-tight text-af-text-primary">
            {{ activeSegment ? `${activeSegment.percent}%` : breakdown.totalLabel }}
          </span>
          <span class="mt-0.5 text-[10px] font-medium text-af-text-muted">
            {{ activeSegment ? activeSegment.label : 'Booking Value' }}
          </span>
        </div>

        <div class="pointer-events-none absolute right-0 top-1 text-right text-[11px]">
          <p class="font-semibold text-af-text-primary">B2B Corporate</p>
          <p class="font-medium text-af-text-muted">{{ computedSegments[1]?.percent ?? 0 }}%</p>
        </div>

        <div class="pointer-events-none absolute bottom-3 left-0 text-left text-[11px]">
          <p class="font-semibold text-af-text-primary">Retail Self-Drive</p>
          <p class="font-medium text-af-text-muted">{{ computedSegments[0]?.percent ?? 0 }}%</p>
        </div>

        <div class="pointer-events-none absolute bottom-1 right-0 text-right text-[11px]">
          <p class="font-semibold text-af-text-primary">Chauffeur &amp; Tours</p>
          <p class="font-medium text-af-text-muted">{{ computedSegments[2]?.percent ?? 0 }}%</p>
        </div>
      </div>

      <div class="mt-2 flex w-full flex-wrap items-center justify-center gap-4 border-t border-af-border-subtle pt-3 text-[11px]">
        <button
          v-for="seg in computedSegments"
          :key="seg.id"
          type="button"
          class="inline-flex items-center gap-1.5 text-af-text-secondary transition hover:text-af-text-primary"
          @mouseenter="activeSegmentId = seg.id"
          @mouseleave="activeSegmentId = null"
        >
          <span class="h-2.5 w-2.5 rounded-full" :style="{ backgroundColor: seg.strokeColor }"></span>
          <span>{{ seg.label }}</span>
        </button>
      </div>
    </div>
  </article>
</template>
