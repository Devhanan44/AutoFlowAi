<script setup>
import { onMounted } from 'vue'
import KpiStatCard from '@/components/common/KpiStatCard.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import { useDashboardStore } from '@/stores/dashboardStore'

const dashboard = useDashboardStore()
onMounted(() => dashboard.fetchDashboard())
</script>

<template>
  <section class="page">
    <header class="page-heading">
      <div><p class="eyebrow">OPERATIONS</p><h1>Overview</h1><p>Fleet activity and operational signals at a glance.</p></div>
      <button type="button" :disabled="dashboard.loading" @click="dashboard.fetchDashboard">
        {{ dashboard.loading ? 'Refreshing…' : 'Refresh data' }}
      </button>
    </header>
    <div class="kpi-grid">
      <KpiStatCard label="Total fleet" :value="dashboard.vehicleCount" delta="Vehicles in inventory">
        <template #icon>▰</template>
      </KpiStatCard>
      <KpiStatCard label="Available" :value="dashboard.availableCount" tone="success" delta="Ready for booking">
        <template #icon>✓</template>
      </KpiStatCard>
      <KpiStatCard label="Active trips" :value="dashboard.activeTrips" tone="warning" delta="Currently on the road">
        <template #icon>↗</template>
      </KpiStatCard>
      <KpiStatCard
        label="Dynamic surge"
        :value="dashboard.surgeActive ? 'Active' : 'Normal'"
        :tone="dashboard.surgeActive ? 'warning' : 'primary'"
        delta="Based on fleet utilization"
      >
        <template #icon>⌁</template>
      </KpiStatCard>
    </div>
    <div v-if="dashboard.errors.length" class="notice" role="status">
      <strong>Some dashboard services are unavailable.</strong>
      <ul><li v-for="error in dashboard.errors" :key="error">{{ error }}</li></ul>
    </div>
    <section class="panel">
      <header class="panel-heading"><div><p class="eyebrow">LIVE MONITORING</p><h2>Recent security alerts</h2></div></header>
      <div v-if="dashboard.recentAlerts.length" class="alert-list">
        <article v-for="(alert, index) in dashboard.recentAlerts" :key="alert.id ?? index" class="alert-row">
          <div><strong>{{ alert.title || alert.type || 'Fleet alert' }}</strong><p>{{ alert.message || alert.description }}</p></div>
          <StatusBadge :status="alert.severity || alert.status || 'warning'" />
        </article>
      </div>
      <p v-else class="empty">No security alerts are currently available.</p>
    </section>
  </section>
</template>

<style scoped>
.page {
  display: grid;
  gap: 1.5rem;
}

.page-heading,
.panel-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
}

.page-heading h1,
h2,
.page-heading p {
  margin: 0;
}

.page-heading h1 {
  margin: 0.2rem 0;
  font-size: clamp(1.8rem, 3vw, 2.5rem);
}

.page-heading p:not(.eyebrow),
.empty,
.alert-row p {
  color: var(--text-muted);
}

.eyebrow {
  margin: 0;
  color: var(--accent-primary);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.13em;
}

button {
  padding: 0.65rem 0.85rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--text-primary);
}

.kpi-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 1rem;
}

.notice {
  padding: 1rem;
  border: 1px solid var(--accent-warning);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--text-muted);
  overflow-wrap: anywhere;
}

.notice ul {
  margin-bottom: 0;
}

.panel {
  padding: 1.2rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  background: var(--bg-surface);
}

.alert-list {
  display: grid;
  gap: 0.5rem;
  margin-top: 1rem;
}

.alert-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.8rem 0;
  border-top: 1px solid var(--border-subtle);
}

.alert-row p,
.empty {
  margin: 0.35rem 0 0;
  font-size: 0.85rem;
}

@media (max-width: 1000px) {
  .kpi-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 560px) {
  .kpi-grid {
    grid-template-columns: 1fr;
  }

  .page-heading {
    flex-direction: column;
  }
}
</style>
