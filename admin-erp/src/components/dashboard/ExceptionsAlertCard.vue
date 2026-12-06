<script setup>
import { computed } from 'vue'

const props = defineProps({
  model: { type: Object, required: true },
  copy: { type: Object, required: true },
  selectedId: { type: [String, Number], default: null },
})
const emit = defineEmits(['select'])

const highPriority = computed(() => props.model.criticalCount)
function severityClass(severity) {
  return /critical|high/i.test(String(severity))
    ? 'bg-af-accent-danger'
    : 'bg-af-accent-warning'
}
</script>

<template>
  <article class="rounded-xl border border-af-border-subtle bg-af-bg-surface p-5 shadow-sm">
    <h2 class="text-sm font-semibold text-af-text-primary">{{ copy.title }}</h2>
    <div class="mt-4 grid grid-cols-[8px_minmax(0,1fr)] overflow-hidden rounded-lg">
      <span class="bg-af-accent-danger"></span>
      <div class="bg-af-accent-warning-soft p-4 text-af-text-primary">
        <p class="text-sm font-medium">{{ copy.bannerTitle }}</p>
        <div class="mt-1 flex flex-wrap items-baseline gap-x-2 gap-y-1">
          <span class="text-3xl font-semibold leading-none tabular-nums text-af-accent-danger">{{ highPriority }}</span>
          <span class="text-sm">{{ model.criticalCount }} {{ copy.criticalLabel }}, {{ model.warningCount }} {{ copy.warningLabel }}</span>
        </div>
      </div>
    </div>
    <div class="mt-3 divide-y divide-af-border-subtle">
      <button
        v-for="item in model.items"
        :key="item.id"
        type="button"
        class="flex w-full items-center justify-between gap-3 py-2.5 text-left text-sm transition hover:bg-af-bg-subtle"
        :class="selectedId === item.id ? 'bg-af-bg-subtle' : ''"
        @click="emit('select', item)"
      >
        <span class="flex min-w-0 items-center gap-2">
          <span class="h-2 w-2 shrink-0 rounded-full" :class="severityClass(item.severity)"></span>
          <span class="truncate text-af-text-primary">{{ item.label }}</span>
        </span>
        <span class="shrink-0 tabular-nums text-af-text-muted">{{ item.count }}</span>
      </button>
      <p v-if="!model.items.length" class="py-3 text-sm text-af-text-muted">{{ copy.empty }}</p>
    </div>
  </article>
</template>
