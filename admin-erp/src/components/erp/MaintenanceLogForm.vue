<script setup>
import { reactive } from 'vue'

const emit = defineEmits(['submit'])
const form = reactive({ vehicle_id: '', description: '', mileage_km: '', cost_pkr: 0 })

function submit() {
  emit('submit', {
    ...form,
    vehicle_id: Number(form.vehicle_id),
    mileage_km: form.mileage_km === '' ? null : Number(form.mileage_km),
    cost_pkr: Number(form.cost_pkr),
  })
}
</script>

<template>
  <form class="erp-form" @submit.prevent="submit">
    <h2>Log maintenance</h2>
    <label>Vehicle ID<input v-model.number="form.vehicle_id" type="number" min="1" required /></label>
    <label>Service details<textarea v-model.trim="form.description" required></textarea></label>
    <label>Odometer (km)<input v-model.number="form.mileage_km" type="number" min="0" /></label>
    <label>Service cost (PKR)<input v-model.number="form.cost_pkr" type="number" min="0" step="0.01" required /></label>
    <button type="submit">Save maintenance log</button>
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

input,
textarea {
  padding: 0.65rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-app);
  color: var(--text-primary);
}

textarea {
  min-height: 4.5rem;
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
