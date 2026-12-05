<script setup>
import ModalDrawer from './ModalDrawer.vue'

defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, default: 'Confirm action' },
  message: { type: String, required: true },
  confirmLabel: { type: String, default: 'Confirm' },
  danger: { type: Boolean, default: false },
})

const emit = defineEmits(['update:open', 'confirm'])
</script>

<template>
  <ModalDrawer :open="open" :title="title" @update:open="emit('update:open', $event)">
    <p class="message">{{ message }}</p>
    <template #footer>
      <button class="button secondary" type="button" @click="emit('update:open', false)">Cancel</button>
      <button class="button" :class="{ danger }" type="button" @click="emit('confirm')">
        {{ confirmLabel }}
      </button>
    </template>
  </ModalDrawer>
</template>

<style scoped>
.message {
  color: var(--text-muted);
  line-height: 1.6;
}

.button {
  padding: 0.65rem 0.9rem;
  border: 1px solid var(--accent-primary);
  border-radius: var(--radius-sm);
  background: var(--accent-primary);
  color: var(--bg-sidebar);
  font-weight: 700;
}

.button.secondary {
  border-color: var(--border-subtle);
  background: var(--bg-raised);
  color: var(--text-primary);
}

.button.danger {
  border-color: var(--accent-danger);
  background: var(--accent-danger);
}
</style>
