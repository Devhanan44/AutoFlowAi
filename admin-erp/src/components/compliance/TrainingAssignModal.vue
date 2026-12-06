<script setup>
import { ref, watch } from 'vue'
import ComplianceDialog from '@/components/compliance/ComplianceDialog.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  courses: { type: Array, default: () => [] },
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'assign'])
const courseKey = ref('')
const driverName = ref('')
const dueDate = ref('')

watch(
  () => props.open,
  (open) => {
    if (!open) return
    courseKey.value = props.courses[0]?.key ?? ''
    driverName.value = ''
    dueDate.value = ''
  },
  { immediate: true },
)

function submit() {
  emit('assign', {
    course_key: courseKey.value,
    driver_name: driverName.value.trim(),
    due_date: dueDate.value,
  })
}
</script>

<template>
  <ComplianceDialog :open="open" title="Assign training" @close="emit('close')">
    <form class="space-y-4" @submit.prevent="submit">
      <label class="block text-sm font-medium text-af-text-secondary">
        Training course
        <select v-model="courseKey" required class="mt-1.5 min-h-11 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-af-text-primary focus:border-af-accent-primary focus:outline-none">
          <option v-for="course in courses" :key="course.key" :value="course.key">{{ course.title }}</option>
        </select>
      </label>
      <label class="block text-sm font-medium text-af-text-secondary">
        Driver name
        <input v-model="driverName" type="text" maxlength="120" required autocomplete="name" placeholder="Enter driver's name" class="mt-1.5 min-h-11 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-af-text-primary focus:border-af-accent-primary focus:outline-none" />
      </label>
      <label class="block text-sm font-medium text-af-text-secondary">
        Completion due date
        <input v-model="dueDate" type="date" required class="mt-1.5 min-h-11 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-af-text-primary focus:border-af-accent-primary focus:outline-none" />
      </label>
      <div class="flex justify-end gap-2 pt-2">
        <button type="button" class="min-h-10 rounded-lg border border-af-border-subtle px-4 text-sm font-medium text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('close')">Cancel</button>
        <button type="submit" class="min-h-10 rounded-lg bg-af-accent-primary px-4 text-sm font-semibold text-af-text-inverse disabled:opacity-60" :disabled="saving || !courses.length">
          {{ saving ? 'Assigning…' : 'Assign course' }}
        </button>
      </div>
    </form>
  </ComplianceDialog>
</template>
