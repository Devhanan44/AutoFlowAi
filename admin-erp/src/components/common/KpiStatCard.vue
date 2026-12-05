<script setup>
defineProps({
  label: { type: String, required: true },
  value: { type: [String, Number], default: '—' },
  delta: { type: String, default: '' },
  tone: { type: String, default: 'primary' },
})
</script>

<template>
  <article class="kpi-card" :class="`tone-${tone}`">
    <div class="kpi-heading">
      <span>{{ label }}</span>
      <span class="kpi-icon"><slot name="icon">↗</slot></span>
    </div>
    <strong class="kpi-value">{{ value }}</strong>
    <span v-if="delta" class="kpi-delta">{{ delta }}</span>
  </article>
</template>

<style scoped>
.kpi-card {
  display: grid;
  min-height: 9.5rem;
  align-content: space-between;
  gap: 1rem;
  padding: 1.2rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  background: var(--bg-surface);
}

.kpi-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: var(--text-muted);
  font-size: 0.85rem;
}

.kpi-icon {
  color: var(--accent-primary);
}

.kpi-value {
  font-size: clamp(1.7rem, 3vw, 2.4rem);
  letter-spacing: -0.04em;
}

.kpi-delta {
  color: var(--text-muted);
  font-size: 0.75rem;
}

.tone-danger .kpi-icon {
  color: var(--accent-danger);
}

.tone-warning .kpi-icon {
  color: var(--accent-warning);
}

.tone-success .kpi-icon {
  color: var(--accent-success);
}
</style>
