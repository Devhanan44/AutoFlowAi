<script setup>
import { computed, reactive, watch } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  kind: { type: String, default: 'vehicle' },
  mode: { type: String, default: 'create' },
  record: { type: Object, default: null },
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'submit'])

const form = reactive({
  asset_code: '',
  name: '',
  category: '',
  make: '',
  model: '',
  brand: '',
  model_year: new Date().getFullYear(),
  plate_number: '',
  chassis_no: '',
  seats: 5,
  transmission: 'Automatic',
  base_rate_per_day: '',
  current_mileage: 0,
  status: 'available',
  location: '',
  operator_name: '',
  assigned_to: '',
  last_service_date: '',
  next_service_due: '',
  latitude: '',
  longitude: '',
})

const isVehicle = computed(() => props.kind === 'vehicle')
const isReadOnly = computed(() => props.mode === 'view')
const isInspection = computed(() => props.mode === 'inspect')
const title = computed(() => {
  const noun = isVehicle.value ? 'Vehicle' : 'Asset'
  if (props.mode === 'create') return `Add new ${noun.toLowerCase()}`
  if (props.mode === 'edit') return `Edit ${noun.toLowerCase()}`
  if (props.mode === 'inspect') return `Schedule ${isVehicle.value ? 'service' : 'inspection'}`
  return `${noun} details`
})

function resetForm() {
  const source = props.record?.source ?? {}
  Object.assign(form, {
    asset_code: source.asset_code ?? '',
    name: source.name ?? '',
    category: source.category ?? '',
    make: source.make ?? '',
    model: source.model ?? '',
    brand: source.brand ?? '',
    model_year: source.model_year ?? new Date().getFullYear(),
    plate_number: source.plate_number ?? '',
    chassis_no: source.chassis_no ?? '',
    seats: source.seats ?? 5,
    transmission: source.transmission ?? 'Automatic',
    base_rate_per_day: source.base_rate_per_day ?? '',
    current_mileage: source.current_mileage ?? 0,
    status: source.status ?? (isVehicle.value ? 'available' : 'operational'),
    location: source.location ?? '',
    operator_name: source.operator_name ?? '',
    assigned_to: source.assigned_to ?? '',
    last_service_date: source.last_service_date ?? '',
    next_service_due: source.next_service_due ?? '',
    latitude: source.latitude ?? '',
    longitude: source.longitude ?? '',
  })
}

watch(
  () => [props.open, props.record, props.kind, props.mode],
  resetForm,
  { immediate: true },
)

function optionalNumber(value) {
  return value === '' || value === null || value === undefined ? null : Number(value)
}

function submit() {
  const common = {
    status: form.status,
    location: form.location || null,
    last_service_date: form.last_service_date || null,
    next_service_due: form.next_service_due || null,
    latitude: optionalNumber(form.latitude),
    longitude: optionalNumber(form.longitude),
  }
  if (isVehicle.value) {
    emit('submit', {
      ...common,
      name: form.name,
      brand: form.brand,
      model_year: Number(form.model_year),
      plate_number: form.plate_number,
      chassis_no: form.chassis_no,
      category: form.category,
      seats: Number(form.seats),
      transmission: form.transmission,
      base_rate_per_day: Number(form.base_rate_per_day),
      current_mileage: Number(form.current_mileage),
      operator_name: form.operator_name || null,
    })
    return
  }
  emit('submit', {
    ...common,
    asset_code: form.asset_code,
    name: form.name,
    category: form.category,
    make: form.make || null,
    model: form.model || null,
    assigned_to: form.assigned_to || null,
  })
}
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="fixed inset-0 z-[70] flex justify-end bg-af-bg-sidebar/50" @click.self="emit('close')">
      <section class="flex h-full w-full max-w-xl flex-col border-l border-af-border-subtle bg-af-bg-surface shadow-2xl" role="dialog" aria-modal="true" :aria-label="title">
        <header class="flex items-center justify-between border-b border-af-border-subtle px-5 py-4">
          <div>
            <h2 class="text-lg font-semibold text-af-text-primary">{{ title }}</h2>
            <p v-if="record" class="mt-1 text-xs text-af-text-muted">{{ record.label }}</p>
          </div>
          <button type="button" class="rounded-lg px-3 py-1 text-2xl leading-none text-af-text-muted hover:bg-af-bg-subtle" aria-label="Close dialog" @click="emit('close')">×</button>
        </header>

        <form class="flex-1 space-y-5 overflow-y-auto p-5" @submit.prevent="submit">
          <div v-if="isVehicle && !isInspection" class="grid gap-4 sm:grid-cols-2">
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Vehicle name<input v-model.trim="form.name" required maxlength="120" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Make / brand<input v-model.trim="form.brand" required maxlength="80" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Model year<input v-model.number="form.model_year" type="number" min="1886" max="2100" required :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Vehicle ID / plate<input v-model.trim="form.plate_number" required maxlength="32" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Chassis number<input v-model.trim="form.chassis_no" required maxlength="64" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Type / category<input v-model.trim="form.category" required maxlength="64" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Seats<input v-model.number="form.seats" type="number" min="1" required :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Transmission<input v-model.trim="form.transmission" required :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Daily rate<input v-model.number="form.base_rate_per_day" type="number" min="1" required :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Current mileage<input v-model.number="form.current_mileage" type="number" min="0" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Assigned operator<input v-model.trim="form.operator_name" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
          </div>

          <div v-if="!isVehicle && !isInspection" class="grid gap-4 sm:grid-cols-2">
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Asset ID<input v-model.trim="form.asset_code" required maxlength="32" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Asset name<input v-model.trim="form.name" required maxlength="120" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Type / category<input v-model.trim="form.category" required maxlength="64" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Make<input v-model.trim="form.make" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Model<input v-model.trim="form.model" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Assigned to<input v-model.trim="form.assigned_to" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
          </div>

          <div v-if="!isReadOnly" class="grid gap-4 sm:grid-cols-2">
            <label v-if="!isInspection" class="space-y-1 text-xs font-medium text-af-text-secondary">Current status
              <select v-model="form.status" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary">
                <option v-if="isVehicle" value="available">Operational</option>
                <option v-if="isVehicle" value="on_trip">In operation</option>
                <option value="maintenance">Maintenance</option>
                <option value="inactive">Inactive</option>
                <option v-if="!isVehicle" value="operational">Operational</option>
                <option v-if="!isVehicle" value="in_field">In field</option>
              </select>
            </label>
            <label v-if="!isInspection" class="space-y-1 text-xs font-medium text-af-text-secondary">Location<input v-model.trim="form.location" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Last service date<input v-model="form.last_service_date" type="date" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">{{ isVehicle ? 'Next service due' : 'Next inspection due' }}<input v-model="form.next_service_due" type="date" :required="isInspection" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary" /></label>
          </div>

          <div v-if="!isInspection" class="grid gap-4 sm:grid-cols-2">
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Latitude<input v-model.number="form.latitude" type="number" min="-90" max="90" step="any" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
            <label class="space-y-1 text-xs font-medium text-af-text-secondary">Longitude<input v-model.number="form.longitude" type="number" min="-180" max="180" step="any" :disabled="isReadOnly" class="w-full rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2 text-sm text-af-text-primary disabled:opacity-70" /></label>
          </div>

          <footer class="flex justify-end gap-2 border-t border-af-border-subtle pt-4">
            <button type="button" class="rounded-lg border border-af-border-subtle px-4 py-2 text-sm font-medium text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('close')">Close</button>
            <button v-if="!isReadOnly" type="submit" class="rounded-lg bg-af-accent-primary px-4 py-2 text-sm font-semibold text-af-text-inverse disabled:opacity-60" :disabled="saving">
              {{ saving ? 'Saving…' : (isInspection ? 'Schedule' : 'Save') }}
            </button>
          </footer>
        </form>
      </section>
    </div>
  </Teleport>
</template>
