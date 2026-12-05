<script setup>
import { ref } from 'vue'

const props = defineProps({ bookingId: { type: [String, Number], default: '' } })
const emit = defineEmits(['audit'])
const pickupPhotos = ref([])
const returnPhotos = ref([])
const auditError = ref('')

function filesToList(event, imageType) {
  const selectedFiles = Array.from(event.target.files || [])
  if (imageType === 'pickup') pickupPhotos.value = selectedFiles
  else returnPhotos.value = selectedFiles
}

function submitAudit() {
  auditError.value = ''
  if (pickupPhotos.value.length === 0 || returnPhotos.value.length === 0) {
    auditError.value = 'Add at least one pickup and one return photo.'
    return
  }
  const payload = new FormData()
  for (const file of pickupPhotos.value) payload.append('pickup_images', file)
  for (const file of returnPhotos.value) payload.append('return_images', file)
  emit('audit', { bookingId: props.bookingId, payload })
}
</script>

<template>
  <section class="damage-panel">
    <h2>AI Vision damage audit</h2>
    <p>Compare vehicle condition at pickup and return for a booking.</p>
    <div class="columns">
      <label>Pickup photos<input type="file" accept="image/*" multiple @change="filesToList($event, 'pickup')" /></label>
      <label>Return photos<input type="file" accept="image/*" multiple @change="filesToList($event, 'return')" /></label>
    </div>
    <p v-if="auditError" class="error" role="alert">{{ auditError }}</p>
    <button type="button" @click="submitAudit">Run comparison</button>
  </section>
</template>

<style scoped>
.damage-panel {
  display: grid;
  gap: 0.8rem;
  padding: 1.2rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  background: var(--bg-surface);
}

h2,
p {
  margin: 0;
}

p {
  color: var(--text-muted);
}

.columns {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
}

label {
  display: grid;
  gap: 0.5rem;
}

input {
  max-width: 100%;
  color: var(--text-muted);
}

button {
  justify-self: start;
  padding: 0.65rem 0.8rem;
  border: 0;
  border-radius: var(--radius-sm);
  background: var(--accent-primary);
  color: var(--bg-sidebar);
  font-weight: 700;
}

.error {
  color: var(--accent-danger);
}

@media (max-width: 600px) {
  .columns {
    grid-template-columns: 1fr;
  }
}
</style>
