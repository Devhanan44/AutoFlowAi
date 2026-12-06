<script setup>
const props = defineProps({
  modelValue: { type: Object, required: true },
  statuses: { type: Array, required: true },
  categories: { type: Array, required: true },
  labels: { type: Object, required: true },
})
const emit = defineEmits(['update:modelValue'])

function update(key, value) {
  emit('update:modelValue', { ...props.modelValue, [key]: value })
}
</script>

<template>
  <div class="grid gap-2 sm:grid-cols-[minmax(220px,1fr)_180px_180px_160px]">
    <label class="sr-only" :for="labels.searchId">{{ labels.search }}</label>
    <input
      :id="labels.searchId"
      :value="modelValue.search"
      type="search"
      class="min-h-10 rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none placeholder:text-af-text-muted focus:border-af-accent-primary"
      :placeholder="labels.search"
      @input="update('search', $event.target.value)"
    />
    <select
      :value="modelValue.kind"
      class="min-h-10 rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"
      :aria-label="labels.kind"
      @change="update('kind', $event.target.value)"
    >
      <option value="all">{{ labels.allTypes }}</option>
      <option value="vehicle">{{ labels.vehicles }}</option>
      <option value="asset">{{ labels.assets }}</option>
    </select>
    <select
      :value="modelValue.status"
      class="min-h-10 rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"
      :aria-label="labels.status"
      @change="update('status', $event.target.value)"
    >
      <option value="">{{ labels.allStatuses }}</option>
      <option v-for="status in statuses" :key="status.value" :value="status.value">{{ status.label }}</option>
    </select>
    <select
      :value="modelValue.category"
      class="min-h-10 rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"
      :aria-label="labels.category"
      @change="update('category', $event.target.value)"
    >
      <option value="">{{ labels.allCategories }}</option>
      <option v-for="category in categories" :key="category" :value="category">{{ category }}</option>
    </select>
  </div>
</template>
