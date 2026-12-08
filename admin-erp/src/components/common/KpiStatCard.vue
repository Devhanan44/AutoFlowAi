<script setup>
import { computed } from 'vue'

const props = defineProps({
  label: { type: String, required: true },
  value: { type: [String, Number], default: null },
  subtext: { type: String, default: '' },
  badgeText: { type: String, default: '' },
  tone: { type: String, default: 'primary' },
})

const toneClasses = computed(() => ({
  primary: 'border-t-af-accent-primary',
  success: 'border-t-af-accent-success',
  warning: 'border-t-af-accent-warning',
  danger: 'border-t-af-accent-danger',
}[props.tone] || 'border-t-af-accent-primary'))

const badgeClasses = computed(() => ({
  primary: 'bg-af-accent-primary/10 text-af-accent-primary',
  success: 'bg-af-accent-success/10 text-af-accent-success',
  warning: 'bg-af-accent-warning/10 text-af-accent-warning',
  danger: 'bg-af-accent-danger/10 text-af-accent-danger',
}[props.tone] || 'bg-af-accent-primary/10 text-af-accent-primary'))
</script>

<template>
  <article class="min-h-[88px] rounded-[4px] border border-t-2 border-af-border-subtle bg-af-bg-surface px-4 py-3 shadow-[0_1px_2px_rgba(23,32,51,0.04)]" :class="toneClasses">
    <div class="flex items-start justify-between">
      <p class="text-[9px] font-semibold uppercase tracking-wide text-af-text-muted">{{ label }}</p>
      <span v-if="badgeText" class="rounded px-1.5 py-0.5 text-[8px] font-semibold" :class="badgeClasses">{{ badgeText }}</span>
    </div>
    <p class="mt-2 text-[18px] font-semibold leading-none text-af-text-primary">{{ value ?? '—' }}</p>
    <p v-if="subtext" class="mt-2 text-[8px] text-af-text-muted">{{ subtext }}</p>
  </article>
</template>
