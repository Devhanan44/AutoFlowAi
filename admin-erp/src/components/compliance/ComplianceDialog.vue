<script setup>
defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, required: true },
})
const emit = defineEmits(['close'])
</script>

<template>
  <Teleport to="body">
    <div
      v-if="open"
      class="fixed inset-0 z-50 flex items-center justify-center bg-af-bg-sidebar/60 p-4"
      @click.self="emit('close')"
      @keydown.esc="emit('close')"
    >
      <section
        class="flex max-h-[min(90vh,760px)] w-full max-w-xl flex-col overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-2xl"
        role="dialog"
        aria-modal="true"
        :aria-label="title"
      >
        <header class="flex items-center justify-between gap-4 border-b border-af-border-subtle px-5 py-4">
          <h2 class="text-lg font-semibold text-af-text-primary">{{ title }}</h2>
          <button
            type="button"
            class="grid h-9 w-9 place-items-center rounded-lg text-xl text-af-text-muted hover:bg-af-bg-subtle"
            aria-label="Close dialog"
            @click="emit('close')"
          >
            ×
          </button>
        </header>
        <div class="min-h-0 overflow-y-auto p-5"><slot /></div>
        <footer v-if="$slots.footer" class="flex justify-end gap-2 border-t border-af-border-subtle px-5 py-4">
          <slot name="footer" />
        </footer>
      </section>
    </div>
  </Teleport>
</template>
