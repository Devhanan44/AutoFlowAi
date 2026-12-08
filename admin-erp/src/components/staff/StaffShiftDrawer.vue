<script setup>
import { computed, reactive, watch } from 'vue'
import ModalDrawer from '@/components/common/ModalDrawer.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  member: { type: Object, default: null },
  trips: { type: Array, default: () => [] },
  vehicles: { type: Array, default: () => [] },
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['update:open', 'save'])
const form = reactive({ status: 'off-duty', vehicle_id: '', trip_id: '' })
const assignableTrips = computed(() => props.trips.filter((trip) => ['approved', 'on_trip'].includes(trip.status)))

watch(() => [props.open, props.member], () => {
  if (!props.open) return
  Object.assign(form, {
    status: props.member?.status || 'off-duty',
    vehicle_id: props.member?.vehicle_id ?? '',
    trip_id: props.member?.trip_id ?? '',
  })
}, { immediate: true })

function save() {
  emit('save', {
    status: form.status,
    vehicle_id: form.vehicle_id === '' ? null : Number(form.vehicle_id),
    trip_id: form.trip_id === '' ? null : Number(form.trip_id),
  })
}
</script>

<template>
  <ModalDrawer :open="open" title="Duty & assignment" @update:open="emit('update:open', $event)">
    <form v-if="member" class="grid gap-4" @submit.prevent="save">
      <div class="rounded-lg bg-af-bg-subtle p-3"><p class="text-sm font-semibold text-af-text-primary">{{ member.full_name }}</p><p class="mt-1 text-xs capitalize text-af-text-muted">{{ member.role_type }} · {{ member.shift_name }} ({{ member.shift_start }}–{{ member.shift_end }})</p></div>
      <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Duty status
        <select v-model="form.status" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary">
          <option value="on-duty">On duty</option><option value="off-duty">Off duty</option><option value="on-trip">On trip</option><option value="in-workshop">In workshop</option><option value="on-leave">On leave</option><option value="available">Available</option>
        </select>
      </label>
      <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Assigned vehicle
        <select v-model="form.vehicle_id" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"><option value="">Unassigned</option><option v-for="vehicle in vehicles" :key="vehicle.id" :value="vehicle.id">{{ vehicle.name }} · {{ vehicle.plate_number }}</option></select>
      </label>
      <label v-if="member.role_type === 'driver'" class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Trip assignment
        <select v-model="form.trip_id" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"><option value="">No trip assigned</option><option v-for="trip in assignableTrips" :key="trip.id" :value="trip.id">{{ trip.booking_code }} · {{ trip.destination }} ({{ trip.status.replace('_', ' ') }})</option></select>
      </label>
      <p v-if="form.status === 'on-trip' && !form.trip_id" class="rounded-lg bg-af-accent-warning-soft p-3 text-xs text-af-text-primary">Select an approved trip before placing a driver on-trip.</p>
      <div class="mt-2 flex justify-end gap-2 border-t border-af-border-subtle pt-4">
        <button type="button" class="rounded-lg border border-af-border-subtle px-4 py-2 text-sm text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('update:open', false)">Cancel</button>
        <button type="submit" class="rounded-lg bg-af-accent-primary px-4 py-2 text-sm font-semibold text-af-text-inverse disabled:opacity-50" :disabled="saving || (form.status === 'on-trip' && !form.trip_id)">{{ saving ? 'Saving…' : 'Save duty status' }}</button>
      </div>
    </form>
  </ModalDrawer>
</template>
