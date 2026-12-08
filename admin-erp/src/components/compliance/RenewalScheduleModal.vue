<script setup>
import { ref, watch } from 'vue'
import ComplianceDialog from '@/components/compliance/ComplianceDialog.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  renewal: { type: Object, default: null },
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'save'])
const category = ref('inspection')
const title = ref('')
const entityLabel = ref('')
const dueDate = ref('')
const scheduledFor = ref('')
const notes = ref('')
const categories = [
  { value: 'inspection', label: 'Vehicle inspection' },
  { value: 'driver_certification', label: 'Driver certification' },
  { value: 'vehicle_safety', label: 'Vehicle safety' },
  { value: 'license', label: 'License renewal' },
  { value: 'other', label: 'Other renewal' },
]

watch(
  () => [props.open, props.renewal],
  ([open, renewal]) => {
    if (!open) return
    category.value = renewal?.category ?? 'inspection'
    title.value = renewal?.title ?? ''
    entityLabel.value = renewal?.entity_label ?? ''
    dueDate.value = renewal?.due_date ?? ''
    scheduledFor.value = renewal?.scheduled_for ?? ''
    notes.value = renewal?.notes ?? ''
  },
  { immediate: true },
)

function submit() {
  if (props.renewal) {
    emit('save', { id: props.renewal.id, scheduled_for: scheduledFor.value })
  } else {
    emit('save', {
      category: category.value,
      title: title.value.trim(),
      entity_label: entityLabel.value.trim(),
      due_date: dueDate.value,
      notes: notes.value.trim(),
    })
  }
}
</script>

<template>
  <ComplianceDialog :open="open" :title="renewal ? 'Schedule renewal' : 'Add compliance renewal'" @close="emit('close')">
    <form class="space-y-4" @submit.prevent="submit">
      <template v-if="renewal">
        <div class="rounded-lg bg-af-bg-subtle p-3">
          <p class="font-medium text-af-text-primary">{{ renewal.entity_label }} · {{ renewal.title }}</p>
          <p class="mt-1 text-sm text-af-text-muted">Due {{ new Date(`${renewal.due_date}T00:00:00`).toLocaleDateString() }}</p>
        </div>
        <label class="block text-sm font-medium text-af-text-secondary">
          Scheduled date
          <input v-model="scheduledFor" type="date" :min="new Date().toISOString().slice(0, 10)" required class="mt-1.5 min-h-11 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-af-text-primary focus:border-af-accent-primary focus:outline-none focus:ring-2 focus:ring-af-accent-primary/15" />
        </label>
      </template>
      <template v-else>
        <label class="block text-sm font-medium text-af-text-secondary">
          Renewal type
          <select v-model="category" required class="mt-1.5 min-h-11 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-af-text-primary focus:border-af-accent-primary focus:outline-none">
            <option v-for="item in categories" :key="item.value" :value="item.value">{{ item.label }}</option>
          </select>
        </label>
        <label class="block text-sm font-medium text-af-text-secondary">
          Renewal description
          <input v-model="title" type="text" maxlength="160" required placeholder="Annual DOT inspection" class="mt-1.5 min-h-11 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-af-text-primary focus:border-af-accent-primary focus:outline-none" />
        </label>
        <label class="block text-sm font-medium text-af-text-secondary">
          Vehicle or driver
          <input v-model="entityLabel" type="text" maxlength="160" required placeholder="Vehicle C2 or Driver name" class="mt-1.5 min-h-11 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-af-text-primary focus:border-af-accent-primary focus:outline-none" />
        </label>
        <label class="block text-sm font-medium text-af-text-secondary">
          Due date
          <input v-model="dueDate" type="date" required class="mt-1.5 min-h-11 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-af-text-primary focus:border-af-accent-primary focus:outline-none" />
        </label>
        <label class="block text-sm font-medium text-af-text-secondary">
          Notes <span class="font-normal text-af-text-muted">(optional)</span>
          <textarea v-model="notes" rows="3" maxlength="2000" class="mt-1.5 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 py-2 text-af-text-primary focus:border-af-accent-primary focus:outline-none"></textarea>
        </label>
      </template>
      <div class="flex justify-end gap-2 pt-2">
        <button type="button" class="min-h-10 rounded-lg border border-af-border-subtle px-4 text-sm font-medium text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('close')">Cancel</button>
        <button type="submit" class="min-h-10 rounded-lg bg-af-accent-primary px-4 text-sm font-semibold text-af-text-inverse disabled:opacity-60" :disabled="saving">
          {{ saving ? 'Saving…' : renewal ? 'Save schedule' : 'Add renewal' }}
        </button>
      </div>
    </form>
  </ComplianceDialog>
</template>
