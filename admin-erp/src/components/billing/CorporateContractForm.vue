<script setup>
import { reactive } from 'vue'

const emit = defineEmits(['submit'])
const form = reactive({
  company_name: '',
  ntn_number: '',
  contact_user_id: '',
  monthly_km_limit: 1000,
  extra_km_rate: 0,
})

function submit() {
  emit('submit', {
    ...form,
    contact_user_id: Number(form.contact_user_id),
    monthly_km_limit: Number(form.monthly_km_limit),
    extra_km_rate: Number(form.extra_km_rate),
  })
}
</script>

<template>
  <form class="contract-form" @submit.prevent="submit">
    <h2>Create a corporate contract</h2>
    <label>Company name<input v-model.trim="form.company_name" required /></label>
    <label>NTN number<input v-model.trim="form.ntn_number" required /></label>
    <label>Corporate user ID<input v-model.number="form.contact_user_id" type="number" min="1" required /></label>
    <label>Monthly distances quota (km)<input v-model.number="form.monthly_km_limit" type="number" min="1" required /></label>
    <label>Extra kilometre rate (PKR)<input v-model.number="form.extra_km_rate" type="number" min="0" step="0.01" required /></label>
    <button type="submit">Create contract</button>
  </form>
</template>

<style scoped>
.contract-form {
  display: grid;
  gap: 0.75rem;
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
