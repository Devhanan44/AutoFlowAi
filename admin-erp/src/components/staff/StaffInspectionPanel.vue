<script setup>
import { computed, reactive, ref, watch } from 'vue'
import ModalDrawer from '@/components/common/ModalDrawer.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  member: { type: Object, default: null },
  vehicles: { type: Array, default: () => [] },
  parts: { type: Array, default: () => [] },
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['update:open', 'save-inspection', 'save-maintenance'])
const mode = ref('inspection')
const inspection = reactive({
  vehicle_id: '',
  inspection_type: 'pickup',
  front_condition: 'Good',
  rear_condition: 'Good',
  left_condition: 'Good',
  right_condition: 'Good',
  odometer_km: '',
  fuel_percent: 100,
  condition_notes: '',
})
const service = reactive({
  vehicle_id: '',
  description: '',
  mileage_km: '',
  cost_pkr: 0,
  maintenance_status: 'in_workshop',
  parts_used: [{ part_id: '', quantity: 1 }],
})
const sideFields = [
  { key: 'front_condition', label: 'Front' },
  { key: 'rear_condition', label: 'Rear' },
  { key: 'left_condition', label: 'Left side' },
  { key: 'right_condition', label: 'Right side' },
]
const availableParts = computed(() => props.parts.filter((part) => part.quantity > 0))

watch(() => [props.open, props.member, props.vehicles], () => {
  if (!props.open) return
  const defaultVehicle = props.member?.vehicle_id ?? props.vehicles[0]?.id ?? ''
  inspection.vehicle_id = defaultVehicle
  service.vehicle_id = defaultVehicle
}, { immediate: true })

function addPart() {
  service.parts_used.push({ part_id: availableParts.value[0]?.id ?? '', quantity: 1 })
}

function saveInspection() {
  if (!props.member) return
  emit('save-inspection', {
    staff_id: props.member.id,
    vehicle_id: Number(inspection.vehicle_id),
    inspection_type: inspection.inspection_type,
    front_condition: inspection.front_condition.trim(),
    rear_condition: inspection.rear_condition.trim(),
    left_condition: inspection.left_condition.trim(),
    right_condition: inspection.right_condition.trim(),
    odometer_km: Number(inspection.odometer_km),
    fuel_percent: Number(inspection.fuel_percent),
    condition_notes: inspection.condition_notes.trim(),
  })
}

function saveMaintenance() {
  if (!props.member) return
  emit('save-maintenance', {
    staff_id: props.member.id,
    vehicle_id: Number(service.vehicle_id),
    description: service.description.trim(),
    mileage_km: service.mileage_km === '' ? null : Number(service.mileage_km),
    cost_pkr: Number(service.cost_pkr),
    maintenance_status: service.maintenance_status,
    parts_used: service.parts_used
      .filter((usage) => usage.part_id !== '' && Number(usage.quantity) > 0)
      .map((usage) => ({ part_id: Number(usage.part_id), quantity: Number(usage.quantity) })),
  })
}
</script>

<template>
  <ModalDrawer :open="open" title="Vehicle inspection & workshop" @update:open="emit('update:open', $event)">
    <div v-if="member" class="grid gap-4">
      <div class="rounded-lg bg-af-bg-subtle p-3"><p class="text-sm font-semibold text-af-text-primary">{{ member.full_name }}</p><p class="mt-1 text-xs capitalize text-af-text-muted">{{ member.role_type }} · {{ member.employee_no }}</p></div>
      <div class="grid grid-cols-2 rounded-lg border border-af-border-subtle p-1" role="tablist" aria-label="Vehicle task">
        <button type="button" role="tab" :aria-selected="mode === 'inspection'" class="rounded-md px-2 py-2 text-xs font-medium" :class="mode === 'inspection' ? 'bg-af-bg-subtle text-af-text-primary' : 'text-af-text-muted'" @click="mode = 'inspection'">Pickup / return</button>
        <button type="button" role="tab" :aria-selected="mode === 'service'" class="rounded-md px-2 py-2 text-xs font-medium" :class="mode === 'service' ? 'bg-af-bg-subtle text-af-text-primary' : 'text-af-text-muted'" @click="mode = 'service'">Workshop service</button>
      </div>

      <form v-if="mode === 'inspection'" class="grid gap-4" @submit.prevent="saveInspection">
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Vehicle
          <select v-model="inspection.vehicle_id" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"><option value="" disabled>Select vehicle</option><option v-for="vehicle in vehicles" :key="vehicle.id" :value="vehicle.id">{{ vehicle.name }} · {{ vehicle.plate_number }}</option></select>
        </label>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Inspection
          <select v-model="inspection.inspection_type" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"><option value="pickup">4-side pickup</option><option value="return">4-side return</option></select>
        </label>
        <fieldset class="grid gap-3">
          <legend class="mb-1 text-xs font-semibold text-af-text-primary">Exterior condition (all four sides)</legend>
          <label v-for="side in sideFields" :key="side.key" class="grid gap-1 text-xs text-af-text-secondary">{{ side.label }}
            <select v-model="inspection[side.key]" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary"><option>Good</option><option>Minor damage</option><option>Needs repair</option></select>
          </label>
        </fieldset>
        <div class="grid grid-cols-2 gap-3">
          <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Odometer (km)<input v-model.number="inspection.odometer_km" type="number" min="0" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" /></label>
          <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Fuel level (%)<input v-model.number="inspection.fuel_percent" type="number" min="0" max="100" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" /></label>
        </div>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Condition notes<textarea v-model.trim="inspection.condition_notes" rows="3" maxlength="2000" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"></textarea></label>
        <button type="submit" class="rounded-lg bg-af-accent-primary px-4 py-2.5 text-sm font-semibold text-af-text-inverse disabled:opacity-50" :disabled="saving || !vehicles.length">{{ saving ? 'Saving inspection…' : 'Save inspection' }}</button>
      </form>

      <form v-else class="grid gap-4" @submit.prevent="saveMaintenance">
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Vehicle
          <select v-model="service.vehicle_id" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"><option value="" disabled>Select vehicle</option><option v-for="vehicle in vehicles" :key="vehicle.id" :value="vehicle.id">{{ vehicle.name }} · {{ vehicle.plate_number }}</option></select>
        </label>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Service details<textarea v-model.trim="service.description" required maxlength="2000" rows="3" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"></textarea></label>
        <div class="grid grid-cols-2 gap-3">
          <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Odometer (km)<input v-model.number="service.mileage_km" type="number" min="0" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" /></label>
          <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Labor/service charge (PKR; excludes listed parts)<input v-model.number="service.cost_pkr" type="number" min="0" step="0.01" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" /></label>
        </div>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Vehicle maintenance status
          <select v-model="service.maintenance_status" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"><option value="in_workshop">In workshop</option><option value="completed">Service completed</option></select>
        </label>
        <div class="grid gap-2">
          <div class="flex items-center justify-between"><h3 class="text-xs font-semibold text-af-text-primary">Parts used</h3><button type="button" class="text-xs font-medium text-af-accent-primary hover:underline" :disabled="!availableParts.length" @click="addPart">+ Add part</button></div>
          <p v-if="!availableParts.length" class="text-xs text-af-text-muted">No spare-parts stock is available to deduct.</p>
          <div v-for="(usage, index) in service.parts_used" :key="index" class="grid grid-cols-[1fr_5rem_auto] gap-2">
            <select v-model="usage.part_id" class="min-w-0 rounded-lg border border-af-border-subtle bg-af-bg-surface px-2 py-2 text-xs text-af-text-primary"><option value="">No part</option><option v-for="part in availableParts" :key="part.id" :value="part.id">{{ part.name }} ({{ part.quantity }})</option></select>
            <input v-model.number="usage.quantity" type="number" min="1" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-2 py-2 text-xs text-af-text-primary" aria-label="Part quantity used" />
            <button v-if="service.parts_used.length > 1" type="button" class="px-2 text-af-accent-danger" aria-label="Remove part" @click="service.parts_used.splice(index, 1)">×</button>
          </div>
        </div>
        <p class="rounded-lg bg-af-bg-subtle p-3 text-xs leading-5 text-af-text-muted">Saving deducts the listed quantities from spare-parts inventory and updates vehicle maintenance status.</p>
        <button type="submit" class="rounded-lg bg-af-accent-primary px-4 py-2.5 text-sm font-semibold text-af-text-inverse disabled:opacity-50" :disabled="saving || !vehicles.length">{{ saving ? 'Saving service log…' : 'Save service log' }}</button>
      </form>
    </div>
  </ModalDrawer>
</template>
