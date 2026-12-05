<script setup>
import StatusBadge from '@/components/common/StatusBadge.vue'

defineProps({
  alerts: { type: Array, default: () => [] },
  vehicles: { type: Array, default: () => [] },
})
const emit = defineEmits(['toggle-immobilizer'])
</script>

<template>
  <section class="feed">
    <header><h2>Security alerts</h2><span>{{ alerts.length }} recent</span></header>
    <ul v-if="alerts.length">
      <li v-for="(alert, index) in alerts" :key="alert.id ?? index">
        <div>
          <strong>{{ alert.title || alert.type || 'Fleet alert' }}</strong>
          <p>{{ alert.message || alert.description || 'Telemetry alert received.' }}</p>
          <small>{{ alert.timestamp || alert.created_at || 'Live event' }}</small>
        </div>
        <StatusBadge :status="alert.severity || alert.status || 'warning'" />
      </li>
    </ul>
    <p v-else class="empty">No live alerts received.</p>
    <div v-if="vehicles.length" class="vehicle-actions">
      <h3>Remote controls</h3>
      <div v-for="vehicle in vehicles" :key="vehicle.vehicle_id" class="vehicle-row">
        <span>{{ vehicle.name || `Vehicle ${vehicle.vehicle_id}` }}</span>
        <button type="button" @click="emit('toggle-immobilizer', vehicle.vehicle_id)">
          {{ vehicle.immobilized ? 'Release immobilizer' : 'Immobilize' }}
        </button>
      </div>
    </div>
  </section>
</template>

<style scoped>
.feed {
  padding: 1.2rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  background: var(--bg-surface);
}

header,
.vehicle-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

header h2,
h3 {
  margin: 0;
}

header span,
small,
.empty {
  color: var(--text-muted);
  font-size: 0.8rem;
}

ul {
  display: grid;
  gap: 0.8rem;
  padding: 0;
  list-style: none;
}

li {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
  padding-bottom: 0.8rem;
  border-bottom: 1px solid var(--border-subtle);
}

p {
  margin: 0.35rem 0;
  color: var(--text-muted);
  font-size: 0.84rem;
}

.vehicle-actions {
  display: grid;
  gap: 0.8rem;
  margin-top: 1.4rem;
}

.vehicle-row button {
  padding: 0.5rem 0.65rem;
  border: 1px solid var(--accent-danger);
  border-radius: var(--radius-sm);
  background: transparent;
  color: var(--accent-danger);
}
</style>
