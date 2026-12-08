<script setup>
import { reactive, watch } from 'vue'
import ModalDrawer from '@/components/common/ModalDrawer.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  staff: { type: Array, default: () => [] },
  member: { type: Object, default: null },
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['update:open', 'generate'])
const form = reactive({ employee_id: '', month: new Date().toISOString().slice(0, 7) })

watch(() => [props.open, props.member, props.staff], () => {
  if (!props.open) return
  form.employee_id = props.member?.id ?? props.staff[0]?.id ?? ''
}, { immediate: true })

function submit() {
  emit('generate', { employee_id: Number(form.employee_id), month: form.month })
}
</script>

<template>
  <ModalDrawer :open="open" title="Generate monthly salary slip" @update:open="emit('update:open', $event)">
    <form class="grid gap-4" @submit.prevent="submit">
      <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Staff member
        <select v-model="form.employee_id" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary">
          <option value="" disabled>Select staff member</option>
          <option v-for="member in staff" :key="member.id" :value="member.id">{{ member.full_name }} · {{ member.role_type }}</option>
        </select>
      </label>
      <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Payroll month
        <input v-model="form.month" type="month" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" />
      </label>
      <p class="rounded-lg bg-af-bg-subtle p-3 text-xs leading-5 text-af-text-muted">The salary slip uses the staff member’s monthly base salary and completed trips recorded for this month.</p>
      <div class="mt-2 flex justify-end gap-2 border-t border-af-border-subtle pt-4">
        <button type="button" class="rounded-lg border border-af-border-subtle px-4 py-2 text-sm text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('update:open', false)">Cancel</button>
        <button type="submit" class="rounded-lg bg-af-accent-primary px-4 py-2 text-sm font-semibold text-af-text-inverse disabled:opacity-50" :disabled="saving || !staff.length">{{ saving ? 'Generating…' : 'Generate & download PDF' }}</button>
      </div>
    </form>
  </ModalDrawer>
</template>
