<script setup>
import { reactive, watch } from 'vue'

const emit = defineEmits(['submit'])
const props = defineProps({ staff: { type: Array, default: () => [] } })
const form = reactive({ staff_id: '', vehicle_id: '', description: '', mileage_km: '', cost_pkr: 0, maintenance_status: 'in_workshop' })

function submit() {
  emit('submit', {
    ...form,
    staff_id: Number(form.staff_id),
    vehicle_id: Number(form.vehicle_id),
    mileage_km: form.mileage_km === '' ? null : Number(form.mileage_km),
    cost_pkr: Number(form.cost_pkr),
    parts_used: [],
  })
}

watch(() => props.staff, (members) => {
  if (!form.staff_id && members.length) form.staff_id = members[0].id
}, { immediate: true })
</script>

<template>
  <form class="erp-form" @submit.prevent="submit">
    <h2>Log maintenance</h2>
    <label>Technician
      <select v-model="form.staff_id" required>
        <option v-for="member in staff" :key="member.id" :value="member.id">{{ member.full_name }} · {{ member.role_type }}</option>
      </select>
    </label>
    <label>Vehicle ID<input v-model.number="form.vehicle_id" type="number" min="1" required /></label>
    <label>Service details<textarea v-model.trim="form.description" required></textarea></label>
    <label>Odometer (km)<input v-model.number="form.mileage_km" type="number" min="0" /></label>
    <label>Service cost (PKR)<input v-model.number="form.cost_pkr" type="number" min="0" step="0.01" required /></label>
    <label>Maintenance status
      <select v-model="form.maintenance_status"><option value="in_workshop">In workshop</option><option value="completed">Service completed</option></select>
    </label>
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
select,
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
