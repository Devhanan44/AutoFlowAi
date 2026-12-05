<script setup>
import { computed } from 'vue'

const props = defineProps({ status: { type: [String, Boolean], default: 'unknown' } })
const normalized = computed(() => String(props.status).toLocaleLowerCase().replaceAll(' ', '_'))
</script>

<template>
  <span class="status-badge" :class="`status-${normalized}`">
    <span class="status-dot"></span>
    {{ String(status).replaceAll('_', ' ') }}
  </span>
</template>

<style scoped>
.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.3rem 0.55rem;
  border: 1px solid var(--border-subtle);
  border-radius: 999px;
  background: var(--bg-raised);
  color: var(--text-muted);
  font-size: 0.72rem;
  font-weight: 650;
  text-transform: capitalize;
}

.status-dot {
  width: 0.4rem;
  height: 0.4rem;
  border-radius: 50%;
  background: currentColor;
}

.status-available,
.status-approved,
.status-verified,
.status-true,
.status-completed,
.status-success {
  color: var(--accent-success);
}

.status-on_trip,
.status-pending,
.status-warning {
  color: var(--accent-warning);
}

.status-maintenance,
.status-cancelled,
.status-false,
.status-breach,
.status-danger {
  color: var(--accent-danger);
}

.status-active {
  color: var(--accent-info);
}
</style>
