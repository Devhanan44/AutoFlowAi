<script setup>
import { reactive } from 'vue'
import { ref } from 'vue'

const emit = defineEmits(['create'])
const form = reactive({ name: '', coordinates: '', max_speed_kmh: 80 })
const error = ref('')

function submit() {
  error.value = ''
  const coordinates = form.coordinates.split(';').map((pair) => {
    const [latitude, longitude] = pair.split(',').map(Number)
    return [latitude, longitude]
  })
  if (
    coordinates.length < 3 ||
    coordinates.some(
      ([latitude, longitude]) =>
        !Number.isFinite(latitude) ||
        !Number.isFinite(longitude) ||
        latitude < -90 ||
        latitude > 90 ||
        longitude < -180 ||
        longitude > 180,
    )
  ) {
    error.value = 'Enter at least three valid latitude,longitude pairs separated by semicolons.'
    return
  }
  emit('create', { name: form.name, coordinates, max_speed_kmh: Number(form.max_speed_kmh) })
  form.name = ''
  form.coordinates = ''
}
</script>

<template>
  <form class="zone-form" @submit.prevent="submit">
    <h2>New geo-fence</h2>
    <label>Zone name<input v-model.trim="form.name" required /></label>
    <label>
      Polygon points
      <textarea v-model.trim="form.coordinates" required placeholder="24.8,67.0; 24.9,67.1; 24.7,67.2"></textarea>
    </label>
    <label>Maximum speed (km/h)<input v-model.number="form.max_speed_kmh" type="number" min="1" required /></label>
    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <button type="submit">Create zone</button>
  </form>
</template>

<style scoped>
.zone-form {
  display: grid;
  gap: 0.8rem;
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
  gap: 0.4rem;
  color: var(--text-muted);
  font-size: 0.8rem;
}

input,
textarea {
  width: 100%;
  padding: 0.65rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-app);
  color: var(--text-primary);
}

textarea {
  min-height: 5rem;
  resize: vertical;
}

button {
  padding: 0.7rem;
  border: 0;
  border-radius: var(--radius-sm);
  background: var(--accent-primary);
  color: var(--bg-sidebar);
  font-weight: 700;
}

.error {
  margin: 0;
  color: var(--accent-danger);
}
</style>
