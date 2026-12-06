<script setup>
import { computed } from 'vue'

const props = defineProps({
  model: { type: Object, required: true },
})

const points = computed(() => {
  const values = props.model.points ?? []
  if (!values.length) return ''
  const min = Math.min(...values)
  const range = Math.max(1, Math.max(...values) - min)
  return values.map((value, index) =>
    `${(index / Math.max(1, values.length - 1)) * 300},${74 - ((value - min) / range) * 58}`,
  ).join(' ')
})
</script>

<template>
  <article class="rounded-xl border border-af-border-subtle bg-af-bg-surface p-5 shadow-sm">
    <h2 class="text-sm font-semibold text-af-text-primary">{{ model.title }}</h2>
    <svg viewBox="0 0 300 88" preserveAspectRatio="none" class="mt-3 h-24 w-full" role="img" :aria-label="model.delta">
      <polyline :points="points" fill="none" stroke="var(--af-accent-primary)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
      <circle v-if="points" cx="300" cy="16" r="3.5" fill="var(--af-accent-primary)" />
    </svg>
    <div class="mt-1">
      <p class="text-4xl font-semibold tracking-tight text-af-text-primary">{{ model.percentage }}%</p>
      <p class="mt-1 text-sm text-af-text-muted">{{ model.delta }}</p>
    </div>
  </article>
</template>
