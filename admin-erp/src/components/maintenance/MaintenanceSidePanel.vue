<script setup>
defineProps({
  overdueOrders: { type: Array, required: true },
  upcomingOrders: { type: Array, required: true },
  mechanicWorkload: { type: Array, required: true },
  serviceDueVehicles: { type: Array, required: true },
})

function formatDate(value) {
  if (!value) return 'Date not recorded'
  const parsed = new Date(value)
  return Number.isNaN(parsed.getTime()) ? 'Date not recorded' : parsed.toLocaleDateString()
}

function isOverdue(value) {
  if (/^\d{4}-\d{2}-\d{2}$/.test(value || '')) {
    const now = new Date()
    const today = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`
    return value < today
  }
  return Boolean(value && new Date(value) < new Date())
}
</script>

<template>
  <aside class="grid content-start gap-3">
    <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <h2 class="text-sm font-semibold text-af-text-primary">Urgent Alerts &amp; Upcoming Schedule</h2>
      <div v-if="overdueOrders.length || upcomingOrders.length" class="mt-3 space-y-3">
        <div v-for="order in overdueOrders.slice(0, 3)" :key="`overdue-${order.id}`">
          <p class="text-[11px] font-semibold text-status-danger">Overdue · {{ order.work_order_code }}</p>
          <p class="mt-0.5 text-[11px] text-af-text-secondary">{{ order.vehicle_name }} ({{ order.vehicle_plate }})</p>
          <p class="text-[10px] text-af-text-muted">{{ order.service_type }} · Due {{ formatDate(order.scheduled_at) }}</p>
        </div>
        <div v-for="order in upcomingOrders.slice(0, 3)" :key="`upcoming-${order.id}`">
          <p class="text-[11px] font-semibold text-af-text-primary">{{ order.service_type }}</p>
          <p class="mt-0.5 text-[11px] text-af-text-secondary">{{ order.vehicle_name }} ({{ order.vehicle_plate }})</p>
          <p class="text-[10px] text-af-text-muted">{{ order.work_order_code }} · {{ formatDate(order.scheduled_at) }}</p>
        </div>
      </div>
      <p v-else class="mt-3 rounded-lg bg-af-bg-subtle px-3 py-5 text-center text-xs text-af-text-muted">
        No overdue or upcoming work orders are recorded.
      </p>
    </article>

    <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <h2 class="text-sm font-semibold text-af-text-primary">Mechanic Workload</h2>
      <div v-if="mechanicWorkload.some((mechanic) => mechanic.activeOrderCount)" class="mt-3 space-y-2.5">
        <div
          v-for="mechanic in mechanicWorkload.filter((member) => member.activeOrderCount)"
          :key="mechanic.id"
          class="flex items-center justify-between gap-3 text-[11px]"
        >
          <span class="min-w-0 truncate text-af-text-secondary">{{ mechanic.full_name }}</span>
          <span class="shrink-0 rounded-full bg-af-accent-primary-soft px-2 py-0.5 font-medium text-af-accent-primary">
            {{ mechanic.activeOrderCount }} active
          </span>
        </div>
      </div>
      <p v-else class="mt-3 rounded-lg bg-af-bg-subtle px-3 py-5 text-center text-xs text-af-text-muted">
        No active work orders are assigned to mechanics.
      </p>
    </article>

    <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <h2 class="text-sm font-semibold text-af-text-primary">Recorded Service Due Dates</h2>
      <div v-if="serviceDueVehicles.length" class="mt-3 space-y-3">
        <div v-for="vehicle in serviceDueVehicles" :key="vehicle.id">
          <p
            class="text-[11px] font-semibold"
            :class="isOverdue(vehicle.next_service_due) ? 'text-status-danger' : 'text-status-warning'"
          >
            {{ isOverdue(vehicle.next_service_due) ? 'Service date overdue' : 'Service due soon' }}
          </p>
          <p class="mt-0.5 text-[11px] text-af-text-secondary">{{ vehicle.brand }} {{ vehicle.name }} ({{ vehicle.plate_number }})</p>
          <p class="text-[10px] text-af-text-muted">
            {{ Number(vehicle.current_mileage || 0).toLocaleString() }} km · Due {{ formatDate(vehicle.next_service_due) }}
          </p>
        </div>
      </div>
      <p v-else class="mt-3 rounded-lg bg-af-bg-subtle px-3 py-4 text-xs text-af-text-muted">
        No service due dates are recorded within the next 30 days. Odometer thresholds are not configured, so odometer-based predictions are unavailable.
      </p>
    </article>
  </aside>
</template>
