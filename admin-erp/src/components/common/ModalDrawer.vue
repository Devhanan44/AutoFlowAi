<script setup>
defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, required: true },
})
const emit = defineEmits(['update:open', 'close'])

function close() {
  emit('update:open', false)
  emit('close')
}
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="drawer-backdrop" @click.self="close">
      <section class="drawer" role="dialog" aria-modal="true" :aria-label="title">
        <header class="drawer-header">
          <h2>{{ title }}</h2>
          <button type="button" aria-label="Close dialog" @click="close">×</button>
        </header>
        <div class="drawer-body"><slot /></div>
        <footer v-if="$slots.footer" class="drawer-footer"><slot name="footer" /></footer>
      </section>
    </div>
  </Teleport>
</template>

<style scoped>
.drawer-backdrop {
  position: fixed;
  z-index: 80;
  inset: 0;
  display: flex;
  justify-content: flex-end;
  background: var(--overlay);
}

.drawer {
  display: flex;
  width: min(34rem, 100%);
  height: 100%;
  flex-direction: column;
  border-left: 1px solid var(--border-subtle);
  background: var(--bg-surface);
  box-shadow: var(--shadow-panel);
}

.drawer-header,
.drawer-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 1rem 1.3rem;
  border-bottom: 1px solid var(--border-subtle);
}

.drawer-header h2 {
  margin: 0;
  font-size: 1.15rem;
}

.drawer-header button {
  border: 0;
  background: transparent;
  color: var(--text-muted);
  font-size: 1.7rem;
}

.drawer-body {
  overflow: auto;
  flex: 1;
  padding: 1.3rem;
}

.drawer-footer {
  justify-content: flex-end;
  border-top: 1px solid var(--border-subtle);
  border-bottom: 0;
}
</style>
