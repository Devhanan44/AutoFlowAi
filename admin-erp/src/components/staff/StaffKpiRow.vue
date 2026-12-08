<script setup>
defineProps({ kpis: { type: Object, required: true } })

const cards = [
  { key: 'total', label: 'Total staff', icon: '♙', tone: 'text-af-accent-primary bg-af-accent-primary-soft' },
  { key: 'onDuty', label: 'On duty', icon: '✓', tone: 'text-af-accent-success bg-af-accent-success-soft' },
  { key: 'onLeave', label: 'On leave', icon: '◷', tone: 'text-af-accent-warning bg-af-accent-warning-soft' },
  { key: 'inWorkshop', label: 'In workshop', icon: '⚙', tone: 'text-af-text-secondary bg-af-bg-subtle' },
]
</script>

<template>
  <section class="grid grid-cols-2 gap-3 xl:grid-cols-4">
    <article v-for="card in cards" :key="card.key" class="flex items-center justify-between rounded-xl border border-af-border-subtle bg-af-bg-card px-4 py-4 shadow-sm">
      <div><p class="text-xs font-medium text-af-text-muted">{{ card.label }}</p><p class="mt-1 text-2xl font-semibold text-af-text-primary">{{ kpis[card.key] }}</p></div>
      <span class="grid h-10 w-10 place-items-center rounded-lg text-lg" :class="card.tone">{{ card.icon }}</span>
    </article>
  </section>
</template>
