<script setup>
import ComplianceDialog from '@/components/compliance/ComplianceDialog.vue'

defineProps({
  open: { type: Boolean, default: false },
  renewal: { type: Object, default: null },
})
const emit = defineEmits(['close', 'schedule'])
</script>

<template>
  <ComplianceDialog :open="open" title="Renewal details" @close="emit('close')">
    <div v-if="renewal" class="space-y-4">
      <div class="flex items-start justify-between gap-3">
        <div>
          <p class="text-lg font-semibold text-af-text-primary">{{ renewal.title }}</p>
          <p class="mt-1 text-sm text-af-text-secondary">{{ renewal.entity_label }}</p>
        </div>
        <span class="rounded-full px-3 py-1 text-xs font-semibold capitalize" :class="renewal.status === 'overdue' ? 'bg-af-accent-danger-soft text-af-accent-danger' : renewal.status === 'completed' ? 'bg-af-accent-success-soft text-af-accent-success' : 'bg-af-accent-warning-soft text-af-accent-warning'">
          {{ renewal.status.replaceAll('_', ' ') }}
        </span>
      </div>
      <dl class="grid grid-cols-2 gap-3 rounded-lg bg-af-bg-subtle p-4 text-sm">
        <dt class="text-af-text-muted">Category</dt><dd class="text-right capitalize text-af-text-primary">{{ renewal.category.replaceAll('_', ' ') }}</dd>
        <dt class="text-af-text-muted">Due date</dt><dd class="text-right text-af-text-primary">{{ new Date(`${renewal.due_date}T00:00:00`).toLocaleDateString() }}</dd>
        <template v-if="renewal.scheduled_for">
          <dt class="text-af-text-muted">Scheduled for</dt><dd class="text-right text-af-text-primary">{{ new Date(`${renewal.scheduled_for}T00:00:00`).toLocaleDateString() }}</dd>
        </template>
        <template v-if="renewal.completed_at">
          <dt class="text-af-text-muted">Completed</dt><dd class="text-right text-af-text-primary">{{ new Date(renewal.completed_at).toLocaleDateString() }}</dd>
        </template>
      </dl>
      <p v-if="renewal.notes" class="text-sm leading-6 text-af-text-secondary">{{ renewal.notes }}</p>
    </div>
    <template #footer>
      <button type="button" class="min-h-10 rounded-lg border border-af-border-subtle px-4 text-sm font-medium text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('close')">Close</button>
      <button
        v-if="renewal && renewal.status !== 'completed'"
        type="button"
        class="min-h-10 rounded-lg bg-af-accent-primary px-4 text-sm font-semibold text-af-text-inverse"
        @click="emit('schedule', renewal)"
      >
        {{ renewal.status === 'scheduled' ? 'Reschedule' : 'Schedule' }}
      </button>
    </template>
  </ComplianceDialog>
</template>
