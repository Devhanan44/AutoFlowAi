<script setup>
defineProps({
  cards: { type: Array, required: true },
})

function buildSparklinePath(points) {
  if (!points || points.length < 2) return ''
  const width = 64
  const height = 28
  const min = Math.min(...points)
  const max = Math.max(...points)
  const range = Math.max(1, max - min)

  const coords = points.map((val, idx) => ({
    x: (idx / (points.length - 1)) * width,
    y: height - 3 - ((val - min) / range) * (height - 6),
  }))

  let d = `M ${coords[0].x.toFixed(1)} ${coords[0].y.toFixed(1)}`
  for (let i = 1; i < coords.length; i += 1) {
    const prev = coords[i - 1]
    const curr = coords[i]
    const midX = ((prev.x + curr.x) / 2).toFixed(1)
    d += ` C ${midX} ${prev.y.toFixed(1)}, ${midX} ${curr.y.toFixed(1)}, ${curr.x.toFixed(1)} ${curr.y.toFixed(1)}`
  }
  return d
}
</script>

<template>
  <section class="grid grid-cols-1 gap-3.5 sm:grid-cols-2 xl:grid-cols-4" aria-label="Reports summary metrics">
    <article
      v-for="card in cards"
      :key="card.id"
      class="flex items-end justify-between gap-2 rounded-xl border border-af-border-subtle bg-af-bg-card p-4 shadow-sm"
    >
      <div class="min-w-0">
        <p class="truncate text-xs font-medium text-af-text-secondary">{{ card.label }}</p>
        <p class="mt-2 whitespace-nowrap text-lg font-bold tracking-tight text-af-text-primary sm:text-xl">
          {{ card.formattedValue }}
        </p>
        <p
          class="mt-1 truncate text-[11px]"
          :class="card.subtitleTone === 'success' ? 'font-medium text-status-success' : 'text-af-text-muted'"
        >
          {{ card.subtitle }}
        </p>
      </div>

      <svg
        width="64"
        height="28"
        viewBox="0 0 64 28"
        class="h-7 w-16 shrink-0 overflow-visible"
        role="img"
        :aria-label="`${card.label} trend`"
      >
        <path
          :d="buildSparklinePath(card.sparkline)"
          fill="none"
          :stroke="card.strokeToken"
          stroke-width="2"
          stroke-linecap="round"
          stroke-linejoin="round"
        />
      </svg>
    </article>
  </section>
</template>
