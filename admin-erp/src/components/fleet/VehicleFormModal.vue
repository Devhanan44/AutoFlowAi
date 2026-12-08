<script setup>
import { reactive, watch } from 'vue'
import ModalDrawer from '@/components/common/ModalDrawer.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  vehicle: { type: Object, default: null },
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['update:open', 'submit'])

const form = reactive({
  name: '',
  brand: '',
  model_year: new Date().getFullYear(),
  plate_number: '',
  chassis_no: '',
  category: 'sedan',
  seats: 5,
  transmission: 'Automatic',
  base_rate_per_day: '',
  image_url: '',
  model_3d_url: '',
  dynamic_rate_multiplier: 1,
  status: 'available',
  current_mileage: 0,
})

watch(
  () => [props.vehicle, props.open],
  () => {
    Object.assign(form, {
      name: props.vehicle?.name ?? '',
      brand: props.vehicle?.brand ?? '',
      model_year: props.vehicle?.model_year ?? new Date().getFullYear(),
      plate_number: props.vehicle?.plate_number ?? '',
      chassis_no: props.vehicle?.chassis_no ?? '',
      category: props.vehicle?.category ?? 'sedan',
      seats: props.vehicle?.seats ?? 5,
      transmission: props.vehicle?.transmission ?? 'Automatic',
      base_rate_per_day: props.vehicle?.base_rate_per_day ?? '',
      image_url: props.vehicle?.image_url ?? '',
      model_3d_url: props.vehicle?.model_3d_url ?? '',
      dynamic_rate_multiplier: props.vehicle?.dynamic_rate_multiplier ?? 1,
      status: props.vehicle?.status ?? 'available',
      current_mileage: props.vehicle?.current_mileage ?? 0,
    })
  },
  { immediate: true },
)

function submit() {
  if (props.vehicle) {
    emit('submit', {
      base_rate_per_day: Number(form.base_rate_per_day),
      dynamic_rate_multiplier: Number(form.dynamic_rate_multiplier),
      status: form.status,
      current_mileage: Number(form.current_mileage),
    })
    return
  }
  const payload = {
    ...form,
    model_year: Number(form.model_year),
    seats: Number(form.seats),
    base_rate_per_day: Number(form.base_rate_per_day),
    image_url: form.image_url || null,
    model_3d_url: form.model_3d_url || null,
  }
  emit('submit', payload)
}
</script>

<template>
  <ModalDrawer
    :open="open"
    :title="vehicle ? 'Edit vehicle' : 'Add vehicle'"
    @update:open="emit('update:open', $event)"
  >
    <form class="form-grid" @submit.prevent="submit">
      <template v-if="vehicle">
        <label>Base daily rate (PKR)<input v-model.number="form.base_rate_per_day" type="number" min="1" required /></label>
        <label>Dynamic rate multiplier<input v-model.number="form.dynamic_rate_multiplier" type="number" min="0.1" step="0.01" required /></label>
        <label>
          Availability status
          <select v-model="form.status">
            <option value="available">Available</option>
            <option value="on_trip">On trip</option>
            <option value="maintenance">Maintenance</option>
          </select>
        </label>
        <label>Current mileage (km)<input v-model.number="form.current_mileage" type="number" min="0" required /></label>
      </template>
      <template v-else>
        <label>Vehicle name<input v-model.trim="form.name" required maxlength="120" /></label>
        <label>Brand<input v-model.trim="form.brand" required maxlength="80" /></label>
        <label>Model year<input v-model.number="form.model_year" type="number" min="1950" required /></label>
        <label>Plate number<input v-model.trim="form.plate_number" required /></label>
        <label>Chassis number<input v-model.trim="form.chassis_no" required /></label>
        <label>Category<input v-model.trim="form.category" required /></label>
        <label>Seats<input v-model.number="form.seats" type="number" min="1" required /></label>
        <label>Transmission<input v-model.trim="form.transmission" required /></label>
        <label>Base daily rate (PKR)<input v-model.number="form.base_rate_per_day" type="number" min="1" required /></label>
        <label>Image URL<input v-model.trim="form.image_url" type="url" /></label>
        <label class="wide">3D model URL<input v-model.trim="form.model_3d_url" type="url" /></label>
      </template>
      <button class="submit-button wide" type="submit" :disabled="saving">
        {{ saving ? 'Saving…' : (vehicle ? 'Save changes' : 'Create vehicle') }}
      </button>
    </form>
  </ModalDrawer>
</template>

<style scoped>
.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1rem;
}

label {
  display: grid;
  gap: 0.4rem;
  color: var(--text-muted);
  font-size: 0.8rem;
}

input {
  min-width: 0;
  padding: 0.7rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-app);
  color: var(--text-primary);
}

select {
  padding: 0.7rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-app);
  color: var(--text-primary);
}

.wide {
  grid-column: 1 / -1;
}

.submit-button {
  padding: 0.75rem;
  border: 0;
  border-radius: var(--radius-sm);
  background: var(--accent-primary);
  color: var(--bg-sidebar);
  font-weight: 750;
}

@media (max-width: 420px) {
  .form-grid {
    grid-template-columns: 1fr;
  }
}
</style>
