<script setup>
const props = defineProps({ modelValue: { type: Object, required: true } })
const emit = defineEmits(['update:modelValue'])

function update(key, value) {
  emit('update:modelValue', { ...props.modelValue, [key]: value })
}
</script>

<template>
  <div class="filters">
    <input
      :value="modelValue.search"
      type="search"
      placeholder="Search name or plate"
      aria-label="Search fleet"
      @input="update('search', $event.target.value)"
    />
    <select :value="modelValue.status" aria-label="Filter by status" @change="update('status', $event.target.value)">
      <option value="">All statuses</option>
      <option value="available">Available</option>
      <option value="on_trip">On trip</option>
      <option value="maintenance">Maintenance</option>
    </select>
    <input
      :value="modelValue.category"
      placeholder="Category"
      aria-label="Filter by category"
      @input="update('category', $event.target.value)"
    />
  </div>
</template>

<style scoped>
.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 0.65rem;
}

input,
select {
  min-width: 10rem;
  padding: 0.65rem 0.75rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--text-primary);
}
</style>
