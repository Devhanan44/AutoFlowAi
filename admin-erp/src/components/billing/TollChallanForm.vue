<script setup>
import { reactive } from 'vue'

const props = defineProps({ bookingId: { type: [String, Number], default: '' }, saving: Boolean })
const emit = defineEmits(['submit'])
const form = reactive({ mtag_amount_pkr: 0, challan_amount_pkr: 0, reference: '' })

function submit() {
  emit('submit', {
    bookingId: props.bookingId,
    payload: {
      mtag_amount_pkr: Number(form.mtag_amount_pkr),
      challan_amount_pkr: Number(form.challan_amount_pkr),
      reference: form.reference.trim() || null,
    },
  })
}
</script>

<template>
  <form class="charge-form" @submit.prevent="submit">
    <h2>M-Tag & challan settlement</h2>
    <p>Booking ID: {{ bookingId || 'Select a booking from the table' }}</p>
    <label>M-Tag toll (PKR)<input v-model.number="form.mtag_amount_pkr" type="number" min="0" step="0.01" required /></label>
    <label>Traffic challan (PKR)<input v-model.number="form.challan_amount_pkr" type="number" min="0" step="0.01" required /></label>
    <label>Reference<input v-model.trim="form.reference" /></label>
    <button type="submit" :disabled="saving || !bookingId">{{ saving ? 'Saving…' : 'Attach charges' }}</button>
  </form>
</template>

<style scoped>
.charge-form {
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

p {
  margin: 0;
  color: var(--text-muted);
  font-size: 0.85rem;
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
