<script setup>
defineProps({
  modelValue: { type: String, default: 'all' },
  counts: { type: Object, required: true },
  search: { type: String, default: '' },
  trafficAvailable: { type: Boolean, default: false },
  activeLayer: { type: String, default: 'dark' },
})
const emit = defineEmits(['update:modelValue', 'update:search', 'update:activeLayer'])

const filters = [
  { id: 'all', label: 'All Vehicles', countKey: 'all' },
  { id: 'on_trip', label: 'On-Trip', countKey: 'on_trip' },
  { id: 'idle', label: 'Idle', countKey: 'idle' },
  { id: 'maintenance', label: 'Maintenance', countKey: 'maintenance' },
]
const layers = [
  { id: 'dark', label: 'Street' },
  { id: 'satellite', label: 'Satellite' },
  { id: 'terrain', label: 'Terrain' },
]
</script>

<template>
  <section class="flex flex-col gap-3 xl:flex-row xl:items-center">
    <div class="flex flex-wrap gap-1 rounded-lg border border-af-border-subtle bg-af-bg-subtle p-1">
      <button
        v-for="filter in filters"
        :key="filter.id"
        type="button"
        class="rounded-md px-3 py-2 text-xs font-medium transition"
        :class="modelValue === filter.id ? 'bg-af-bg-surface text-af-text-primary shadow-sm' : 'text-af-text-secondary hover:bg-af-bg-surface/70'"
        :aria-pressed="modelValue === filter.id"
        @click="emit('update:modelValue', filter.id)"
      >{{ filter.label }} ({{ counts[filter.countKey] }})</button>
    </div>

    <label class="flex min-h-10 min-w-48 flex-1 items-center gap-2 rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 text-af-text-muted focus-within:border-af-accent-primary">
      <span aria-hidden="true">⌕</span>
      <input
        :value="search"
        type="search"
        class="w-full bg-transparent text-xs text-af-text-primary outline-none placeholder:text-af-text-muted"
        placeholder="Filter by plate / driver..."
        aria-label="Filter vehicles by plate or driver"
        @input="emit('update:search', $event.target.value)"
      />
    </label>

    <div class="flex flex-wrap items-center gap-1 rounded-lg border border-af-border-subtle bg-af-bg-subtle p-1" aria-label="Map layers">
      <button
        v-for="layer in layers"
        :key="layer.id"
        type="button"
        class="rounded-md px-3 py-2 text-xs font-medium"
        :class="activeLayer === layer.id ? 'bg-af-bg-surface text-af-text-primary shadow-sm' : 'text-af-text-secondary hover:bg-af-bg-surface/70'"
        :aria-pressed="activeLayer === layer.id"
        @click="emit('update:activeLayer', layer.id)"
      >{{ layer.label }}</button>
      <button
        type="button"
        class="rounded-md px-3 py-2 text-xs font-medium"
        :class="activeLayer === 'traffic' ? 'bg-af-bg-surface text-af-text-primary shadow-sm' : 'text-af-text-secondary'"
        :disabled="!trafficAvailable"
        :aria-pressed="activeLayer === 'traffic'"
        :title="trafficAvailable ? 'Show the configured live traffic tile layer' : 'Configure VITE_TRAFFIC_TILE_URL to enable live traffic'"
        @click="emit('update:activeLayer', 'traffic')"
      >Traffic{{ trafficAvailable ? '' : ' unavailable' }}</button>
    </div>
  </section>
</template>
