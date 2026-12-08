<script setup>
import { computed } from 'vue'

const props = defineProps({
  label: { type: String, required: true },
  value: { type: [String, Number], default: '—' },
  description: { type: String, default: '' },
  icon: { type: String, default: 'fleet' },
  tone: { type: String, default: 'blue' },
})

const toneClasses = computed(() => ({
  blue: 'bg-blue-50 text-blue-700 ring-blue-100',
  green: 'bg-emerald-50 text-emerald-700 ring-emerald-100',
  red: 'bg-red-50 text-red-700 ring-red-100',
  violet: 'bg-violet-50 text-violet-700 ring-violet-100',
}[props.tone] || 'bg-blue-50 text-blue-700 ring-blue-100'))

const icons = {
  fleet: '▰',
  active: '✓',
  alert: '!',
  delivery: '↗',
}
</script>

<template>
  <article class="min-h-40 rounded-xl border border-af-border-subtle bg-white p-5 shadow-sm sm:p-6">
    <div class="flex items-start justify-between gap-4">
      <div>
        <p class="text-sm font-semibold text-slate-600">{{ label }}</p>
        <p class="mt-4 text-3xl font-bold leading-none tracking-tight text-slate-900 sm:text-4xl">{{ value }}</p>
      </div>
      <span class="grid h-12 w-12 shrink-0 place-items-center rounded-xl text-xl font-bold ring-1" :class="toneClasses" aria-hidden="true">
        {{ icons[icon] || icons.fleet }}
      </span>
    </div>
    <p class="mt-4 text-sm text-af-text-muted">{{ description }}</p>
  </article>
</template>
