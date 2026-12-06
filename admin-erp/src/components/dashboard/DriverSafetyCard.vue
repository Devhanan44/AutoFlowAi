<script setup>
import { computed } from 'vue'

const props = defineProps({
  model: { type: Object, required: true },
  copy: { type: Object, required: true },
})
const stars = computed(() =>
  Array.from({ length: props.model.scoreMaximum }, (_, index) => index < Math.round(props.model.score)),
)
</script>

<template>
  <article class="rounded-xl border border-af-border-subtle bg-af-bg-surface p-5 shadow-sm">
    <h2 class="text-sm font-semibold text-af-text-primary">{{ copy.title }}</h2>
    <div class="mt-4 text-center">
      <div class="flex justify-center gap-1 text-xl leading-none text-af-accent-premium" :aria-label="`${model.score} / ${model.scoreMaximum}`">
        <span v-for="(filled, index) in stars" :key="index" :class="filled ? 'text-af-accent-premium' : 'text-af-border-strong'" aria-hidden="true">★</span>
      </div>
      <p class="mt-2 text-2xl font-semibold tabular-nums text-af-text-primary">{{ model.score }}<span class="text-base font-normal text-af-text-muted">/{{ model.scoreMaximum }}</span></p>
      <p class="text-[11px] text-af-text-muted">{{ copy.ratingLabel }}</p>
    </div>
    <div class="mt-4 space-y-3">
      <div v-for="tier in model.tiers" :key="tier.id" class="grid grid-cols-[52px_minmax(0,1fr)_30px] items-center gap-2 text-xs">
        <span class="tabular-nums text-af-text-secondary">{{ tier.label }} ({{ tier.count }})</span>
        <span class="h-2 overflow-hidden rounded-full bg-af-bg-subtle">
          <span class="block h-full rounded-full bg-af-accent-primary" :style="{ width: `${Math.min(100, Math.max(0, tier.percent))}%` }"></span>
        </span>
        <span class="text-right tabular-nums text-af-text-muted">{{ tier.percent }}%</span>
      </div>
    </div>
    <div class="mt-4 flex items-baseline justify-between border-t border-af-border-subtle pt-3">
      <span class="text-sm text-af-text-secondary">{{ copy.indexLabel }}</span>
      <span class="text-xl font-semibold tabular-nums text-af-text-primary">{{ model.safetyIndex }}<span class="text-sm font-normal text-af-text-muted">/{{ model.safetyIndexMaximum }}</span></span>
    </div>
  </article>
</template>
