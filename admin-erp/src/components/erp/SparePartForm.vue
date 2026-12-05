<script setup>
import { reactive } from 'vue'

const emit = defineEmits(['submit'])
const form = reactive({ name: '', sku: '', quantity: 0, low_stock_threshold: 5, unit_cost_pkr: 0 })

function submit() {
  emit('submit', {
    ...form,
    quantity: Number(form.quantity),
    low_stock_threshold: Number(form.low_stock_threshold),
    unit_cost_pkr: Number(form.unit_cost_pkr),
  })
}
</script>

<template>
  <form class="erp-form" @submit.prevent="submit">
    <h2>Add or restock a spare part</h2>
    <label>Name<input v-model.trim="form.name" required /></label>
    <label>SKU<input v-model.trim="form.sku" required /></label>
    <label>Quantity<input v-model.number="form.quantity" type="number" min="0" required /></label>
    <label>Low-stock threshold<input v-model.number="form.low_stock_threshold" type="number" min="0" required /></label>
    <label>Unit cost (PKR)<input v-model.number="form.unit_cost_pkr" type="number" min="0" step="0.01" required /></label>
    <button type="submit">Save part</button>
  </form>
</template>

<style scoped>
.erp-form {
  display: grid;
  gap: 0.7rem;
  padding: 1.2rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  background: var(--bg-surface);
}

h2 {
  margin: 0;
  font-size: 1rem;
}

label {
  display: grid;
  gap: 0.35rem;
  color: var(--text-muted);
  font-size: 0.8rem;
}

input {
  padding: 0.65rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-app);
  color: var(--text-primary);
}

button {
  padding: 0.7rem;
  border: 0;
  border-radius: var(--radius-sm);
  background: var(--accent-primary);
  color: var(--bg-sidebar);
  font-weight: 700;
}
</style>
