<script setup>
defineProps({
  stats: { type: Array, required: true },
})
</script>

<template>
  <section class="grid grid-cols-2 overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm sm:grid-cols-3 xl:grid-cols-6" aria-label="Fleet summary">
    <article v-for="(stat, index) in stats" :key="stat.key" class="border-af-border-subtle px-3 py-2" :class="index ? 'border-l' : ''">
      <p class="min-h-7 text-[11px] font-medium leading-4 text-af-text-secondary">{{ stat.label }}</p>
      <p class="mt-1 text-2xl font-semibold leading-none tabular-nums text-af-text-primary">{{ stat.value }}</p>
    </article>
  </section>
</template>
