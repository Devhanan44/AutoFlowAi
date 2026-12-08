<script setup>
import { reactive, watch } from 'vue'
import ModalDrawer from '@/components/common/ModalDrawer.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  member: { type: Object, default: null },
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['update:open', 'save'])
const form = reactive({
  employee_no: '',
  full_name: '',
  email: '',
  phone: '',
  role_type: 'driver',
  shift_name: 'Morning',
  shift_start: '06:00',
  shift_end: '14:00',
  base_salary_pkr: 0,
  trip_bonus_pkr: 0,
})

watch(() => [props.open, props.member], () => {
  if (!props.open) return
  Object.assign(form, {
    employee_no: props.member?.employee_no || '',
    full_name: props.member?.full_name || '',
    email: props.member?.email || '',
    phone: props.member?.phone || '',
    role_type: props.member?.role_type || 'driver',
    shift_name: props.member?.shift_name || 'Morning',
    shift_start: props.member?.shift_start || '06:00',
    shift_end: props.member?.shift_end || '14:00',
    base_salary_pkr: Number(props.member?.base_salary_pkr || 0),
    trip_bonus_pkr: Number(props.member?.trip_bonus_pkr || 0),
  })
}, { immediate: true })

function submit() {
  const payload = {
    ...form,
    employee_no: form.employee_no.trim().toUpperCase(),
    full_name: form.full_name.trim(),
    email: form.email.trim(),
    base_salary_pkr: Number(form.base_salary_pkr),
    trip_bonus_pkr: Number(form.trip_bonus_pkr),
  }
  if (!props.member) payload.status = 'off-duty'
  emit('save', payload)
}
</script>

<template>
  <ModalDrawer :open="open" :title="member ? 'Edit staff member' : 'Add staff member'" @update:open="emit('update:open', $event)">
    <form class="grid gap-4" @submit.prevent="submit">
      <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Employee number
        <input v-model.trim="form.employee_no" required maxlength="32" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" />
      </label>
      <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Full name
        <input v-model.trim="form.full_name" required maxlength="150" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" />
      </label>
      <div class="grid gap-3 sm:grid-cols-2">
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Role
          <select v-model="form.role_type" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm capitalize text-af-text-primary">
            <option value="driver">Driver</option><option value="mechanic">Mechanic</option><option value="dispatcher">Dispatch</option><option value="workshop">Workshop staff</option>
          </select>
        </label>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Phone
          <input v-model.trim="form.phone" maxlength="32" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" />
        </label>
      </div>
      <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Email
        <input v-model.trim="form.email" type="email" maxlength="255" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" />
      </label>
      <div class="grid gap-3 sm:grid-cols-3">
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Shift
          <select v-model="form.shift_name" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"><option>Morning</option><option>Evening</option><option>Night</option><option>Flexible</option></select>
        </label>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Start
          <input v-model="form.shift_start" type="time" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" />
        </label>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">End
          <input v-model="form.shift_end" type="time" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" />
        </label>
      </div>
      <div class="grid gap-3 sm:grid-cols-2">
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Monthly base salary (PKR)
          <input v-model.number="form.base_salary_pkr" type="number" min="0" step="0.01" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" />
        </label>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Bonus per completed trip (PKR)
          <input v-model.number="form.trip_bonus_pkr" type="number" min="0" step="0.01" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" />
        </label>
      </div>
      <div class="mt-2 flex justify-end gap-2 border-t border-af-border-subtle pt-4">
        <button type="button" class="rounded-lg border border-af-border-subtle px-4 py-2 text-sm text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('update:open', false)">Cancel</button>
        <button type="submit" class="rounded-lg bg-af-accent-primary px-4 py-2 text-sm font-semibold text-af-text-inverse disabled:opacity-50" :disabled="saving">{{ saving ? 'Saving…' : member ? 'Save changes' : 'Add staff' }}</button>
      </div>
    </form>
  </ModalDrawer>
</template>
