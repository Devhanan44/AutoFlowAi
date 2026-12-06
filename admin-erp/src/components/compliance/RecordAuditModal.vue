<script setup>
import { ref, watch } from 'vue'
import ComplianceDialog from '@/components/compliance/ComplianceDialog.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'save'])
const notes = ref('')

watch(() => props.open, (open) => {
  if (open) notes.value = ''
})

function submit() {
  emit('save', notes.value.trim())
}
</script>

<template>
  <ComplianceDialog :open="open" title="Record fleet safety audit" @close="emit('close')">
    <form class="space-y-4" @submit.prevent="submit">
      <p class="text-sm leading-6 text-af-text-secondary">
        Record that a fleet safety audit was completed. The current safety score and timestamp will be saved to the audit history.
      </p>
      <label class="block text-sm font-medium text-af-text-secondary">
        Audit notes <span class="font-normal text-af-text-muted">(optional)</span>
        <textarea v-model="notes" rows="4" maxlength="2000" class="mt-1.5 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 py-2 text-af-text-primary focus:border-af-accent-primary focus:outline-none"></textarea>
      </label>
      <div class="flex justify-end gap-2 pt-2">
        <button type="button" class="min-h-10 rounded-lg border border-af-border-subtle px-4 text-sm font-medium text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('close')">Cancel</button>
        <button type="submit" class="min-h-10 rounded-lg bg-af-accent-primary px-4 text-sm font-semibold text-af-text-inverse disabled:opacity-60" :disabled="saving">
          {{ saving ? 'Recording…' : 'Record audit' }}
        </button>
      </div>
    </form>
  </ComplianceDialog>
</template>
