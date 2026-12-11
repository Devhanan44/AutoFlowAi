<script setup>
import { computed, reactive, ref } from 'vue'

const props = defineProps({
  series: { type: Array, required: true },
})

const visibleSeries = reactive({
  rentalIncome: true,
  b2bLeases: true,
  operatingExpenses: true,
})

const hoveredIndex = ref(null)

const chartConfig = {
  width: 680,
  height: 230,
  padLeft: 56,
  padRight: 18,
  padTop: 18,
  padBottom: 30,
}

const plotWidth = chartConfig.width - chartConfig.padLeft - chartConfig.padRight
const plotHeight = chartConfig.height - chartConfig.padTop - chartConfig.padBottom

const maxScale = computed(() => {
  const maxVal = Math.max(
    0,
    ...props.series.flatMap((d) => [d.rentalIncome, d.b2bLeases, d.operatingExpenses]),
  )
  if (maxVal === 0) return 100000
  const rawStep = maxVal / 4
  const magnitude = 10 ** Math.floor(Math.log10(rawStep))
  const normalized = rawStep / magnitude
  const niceFactor = normalized <= 1 ? 1 : normalized <= 2 ? 2 : normalized <= 5 ? 5 : 10
  return Math.max(4, niceFactor * magnitude * 4)
})

const yTicks = computed(() => {
  const max = maxScale.value
  const steps = 4
  return Array.from({ length: steps + 1 }, (_, idx) => {
    const value = (max / steps) * idx
    const y = chartConfig.padTop + plotHeight - (value / max) * plotHeight
    const label =
      value === 0
        ? '0'
        : value >= 1000
          ? `${Math.round(value / 1000).toLocaleString()}K`
          : Math.round(value).toLocaleString()
    return { value, y, label }
  })
})

const hasData = computed(() =>
  props.series.some((d) => d.rentalIncome > 0 || d.b2bLeases > 0 || d.operatingExpenses > 0),
)

const bars = computed(() => {
  const count = Math.max(1, props.series.length)
  const groupWidth = plotWidth / count
  const barWidth = Math.min(26, groupWidth * 0.25)
  const gap = 6

  return props.series.map((item, idx) => {
    const centerX = chartConfig.padLeft + groupWidth * idx + groupWidth / 2
    const rentalHeight = (item.rentalIncome / maxScale.value) * plotHeight
    const b2bHeight = (item.b2bLeases / maxScale.value) * plotHeight
    const expenseY = chartConfig.padTop + plotHeight - (item.operatingExpenses / maxScale.value) * plotHeight
    const baselineY = chartConfig.padTop + plotHeight

    return {
      ...item,
      idx,
      centerX,
      groupLeft: chartConfig.padLeft + groupWidth * idx,
      groupWidth,
      barWidth,
      rentalX: centerX - barWidth - gap / 2,
      rentalY: baselineY - rentalHeight,
      rentalHeight,
      b2bX: centerX + gap / 2,
      b2bY: baselineY - b2bHeight,
      b2bHeight,
      expenseY,
    }
  })
})

const expenseLinePath = computed(() => {
  if (!bars.value.length) return ''
  let d = `M ${bars.value[0].centerX.toFixed(1)} ${bars.value[0].expenseY.toFixed(1)}`
  for (let i = 1; i < bars.value.length; i += 1) {
    const prev = bars.value[i - 1]
    const curr = bars.value[i]
    const midX = ((prev.centerX + curr.centerX) / 2).toFixed(1)
    d += ` C ${midX} ${prev.expenseY.toFixed(1)}, ${midX} ${curr.expenseY.toFixed(1)}, ${curr.centerX.toFixed(1)} ${curr.expenseY.toFixed(1)}`
  }
  return d
})

const hoveredItem = computed(() =>
  hoveredIndex.value !== null ? bars.value[hoveredIndex.value] : null,
)

function toggleSeries(key) {
  visibleSeries[key] = !visibleSeries[key]
}

function formatPkr(val) {
  return `PKR ${Number(val || 0).toLocaleString('en-PK')}`
}
</script>

<template>
  <article class="flex flex-col rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-sm">
    <div class="flex flex-wrap items-center justify-between gap-2">
      <h2 class="text-sm font-semibold text-af-text-primary">
        Booking Value vs. Recorded Costs (selected period, PKR)
      </h2>
      <span v-if="hoveredItem" class="text-[11px] font-medium text-af-text-secondary">
        {{ hoveredItem.period }} · After recorded costs: {{ formatPkr(hoveredItem.rentalIncome + hoveredItem.b2bLeases - hoveredItem.operatingExpenses) }}
      </span>
      <span v-else-if="!hasData" class="text-[11px] text-af-text-muted">
        No recorded revenue or expenses yet
      </span>
    </div>

    <div class="relative mt-4 flex-1">
      <svg
        :viewBox="`0 0 ${chartConfig.width} ${chartConfig.height}`"
        style="height: 230px; width: 100%;"
        class="w-full select-none"
        role="img"
        aria-label="Booking value versus recorded costs by period"
      >
        <g v-for="tick in yTicks" :key="tick.value">
          <line
            :x1="chartConfig.padLeft"
            :y1="tick.y"
            :x2="chartConfig.width - chartConfig.padRight"
            :y2="tick.y"
            stroke="var(--border-subtle)"
            stroke-width="1"
          />
          <text
            :x="chartConfig.padLeft - 10"
            :y="tick.y + 4"
            text-anchor="end"
            fill="var(--text-muted)"
            font-size="10.5"
          >
            {{ tick.label }}
          </text>
        </g>

        <line
          :x1="chartConfig.padLeft"
          :y1="chartConfig.padTop"
          :x2="chartConfig.padLeft"
          :y2="chartConfig.padTop + plotHeight"
          stroke="var(--af-border-strong)"
          stroke-width="1"
        />
        <line
          :x1="chartConfig.padLeft"
          :y1="chartConfig.padTop + plotHeight"
          :x2="chartConfig.width - chartConfig.padRight"
          :y2="chartConfig.padTop + plotHeight"
          stroke="var(--af-border-strong)"
          stroke-width="1"
        />

        <g
          v-for="bar in bars"
          :key="bar.periodStart"
          class="cursor-pointer"
          @mouseenter="hoveredIndex = bar.idx"
          @mouseleave="hoveredIndex = null"
        >
          <rect
            :x="bar.groupLeft"
            :y="chartConfig.padTop"
            :width="bar.groupWidth"
            :height="plotHeight"
            :fill="hoveredIndex === bar.idx ? 'var(--af-bg-subtle)' : 'transparent'"
            rx="4"
          />
          <rect
            v-if="visibleSeries.rentalIncome"
            :x="bar.rentalX"
            :y="bar.rentalY"
            :width="bar.barWidth"
            :height="bar.rentalHeight"
            rx="3"
            fill="var(--af-accent-primary-strong)"
            class="transition-opacity duration-150"
            :opacity="hoveredIndex === null || hoveredIndex === bar.idx ? 1 : 0.72"
          />
          <rect
            v-if="visibleSeries.b2bLeases"
            :x="bar.b2bX"
            :y="bar.b2bY"
            :width="bar.barWidth"
            :height="bar.b2bHeight"
            rx="3"
            fill="var(--accent-primary)"
            class="transition-opacity duration-150"
            :opacity="hoveredIndex === null || hoveredIndex === bar.idx ? 1 : 0.72"
          />
          <text
            :x="bar.centerX"
            :y="chartConfig.height - 8"
            text-anchor="middle"
            fill="var(--text-muted)"
            font-size="11"
            font-weight="500"
          >
            {{ bar.period }}
          </text>
        </g>

        <path
          v-if="visibleSeries.operatingExpenses"
          :d="expenseLinePath"
          fill="none"
          stroke="var(--status-danger)"
          stroke-width="2.25"
          stroke-linecap="round"
        />

        <g v-if="visibleSeries.operatingExpenses">
          <circle
            v-for="bar in bars"
            :key="`${bar.periodStart}-pt`"
            :cx="bar.centerX"
            :cy="bar.expenseY"
            :r="hoveredIndex === bar.idx ? 4.5 : 3.25"
            fill="var(--status-danger)"
            stroke="var(--bg-surface)"
            stroke-width="1.5"
            class="pointer-events-none"
          />
        </g>
      </svg>

      <div
        v-if="hoveredItem"
        class="pointer-events-none absolute right-2 top-1 z-10 rounded-lg border border-af-border-subtle bg-af-bg-surface/95 px-3 py-2 text-[11px] shadow-md backdrop-blur-sm"
      >
        <p class="font-semibold text-af-text-primary">{{ hoveredItem.period }} Period Breakdown</p>
        <div class="mt-1 space-y-0.5 text-af-text-secondary">
          <p class="flex items-center justify-between gap-4">
            <span class="inline-flex items-center gap-1.5">
              <span class="h-2 w-2 rounded-xs bg-af-accent-primary-strong"></span>
              Retail Booking Value
            </span>
            <span class="font-medium tabular-nums text-af-text-primary">{{ formatPkr(hoveredItem.rentalIncome) }}</span>
          </p>
          <p class="flex items-center justify-between gap-4">
            <span class="inline-flex items-center gap-1.5">
              <span class="h-2 w-2 rounded-xs bg-af-accent-primary"></span>
              B2B Booking Value
            </span>
            <span class="font-medium tabular-nums text-af-text-primary">{{ formatPkr(hoveredItem.b2bLeases) }}</span>
          </p>
          <p class="flex items-center justify-between gap-4">
            <span class="inline-flex items-center gap-1.5">
              <span class="h-2 w-2 rounded-xs bg-status-danger"></span>
              Workshop, Parts &amp; Tolls
            </span>
            <span class="font-medium tabular-nums text-af-text-primary">{{ formatPkr(hoveredItem.operatingExpenses) }}</span>
          </p>
        </div>
      </div>
    </div>

    <div class="mt-2 flex flex-wrap items-center justify-center gap-5 text-xs">
      <button
        type="button"
        class="inline-flex items-center gap-2 transition"
        :class="visibleSeries.rentalIncome ? 'text-af-text-secondary' : 'text-af-text-muted opacity-50 line-through'"
        @click="toggleSeries('rentalIncome')"
      >
        <span class="h-2.5 w-2.5 rounded-xs bg-af-accent-primary-strong"></span>
        <span>Retail Booking Value</span>
      </button>
      <button
        type="button"
        class="inline-flex items-center gap-2 transition"
        :class="visibleSeries.b2bLeases ? 'text-af-text-secondary' : 'text-af-text-muted opacity-50 line-through'"
        @click="toggleSeries('b2bLeases')"
      >
        <span class="h-2.5 w-2.5 rounded-xs bg-af-accent-primary"></span>
        <span>B2B Booking Value</span>
      </button>
      <button
        type="button"
        class="inline-flex items-center gap-2 transition"
        :class="visibleSeries.operatingExpenses ? 'text-af-text-secondary' : 'text-af-text-muted opacity-50 line-through'"
        @click="toggleSeries('operatingExpenses')"
      >
        <span class="h-2.5 w-2.5 rounded-xs bg-status-danger"></span>
        <span>Workshop, Parts &amp; Tolls</span>
      </button>
    </div>
  </article>
</template>
