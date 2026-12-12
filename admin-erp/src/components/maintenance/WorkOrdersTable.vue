<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  orders: { type: Array, required: true },
  categories: { type: Array, required: true },
  search: { type: String, required: true },
  category: { type: String, required: true },
  status: { type: String, required: true },
  priority: { type: String, required: true },
  loading: { type: Boolean, default: false },
  title: { type: String, default: 'Active Work Orders' },
})

const emit = defineEmits([
  'update:search',
  'update:category',
  'update:status',
  'update:priority',
  'clear-filters',
  'edit',
  'complete',
  'delete',
])

const page = ref(1)
const pageSize = 5
const pageCount = computed(() => Math.max(1, Math.ceil(props.orders.length / pageSize)))
const visibleOrders = computed(() =>
  props.orders.slice((page.value - 1) * pageSize, page.value * pageSize),
)

watch(
  () => [props.orders.length, props.search, props.category, props.status, props.priority],
  () => {
    page.value = 1
  },
)

watch(pageCount, (count) => {
  if (page.value > count) page.value = count
})

function statusLabel(status) {
  return {
    in_progress: 'In Progress',
    awaiting_parts: 'Awaiting Parts',
    scheduled: 'Scheduled',
    completed: 'Completed',
    cancelled: 'Cancelled',
  }[status] || status
}

function statusClass(status) {
  if (status === 'completed') return 'bg-af-accent-success-soft text-status-success'
  if (status === 'awaiting_parts') return 'bg-af-accent-warning-soft text-status-warning'
  if (status === 'cancelled') return 'bg-af-bg-subtle text-af-text-muted'
  if (status === 'scheduled') return 'bg-af-accent-secondary-soft text-af-accent-primary'
  return 'bg-af-accent-primary-soft text-af-accent-primary'
}

function priorityClass(priority) {
  if (priority === 'critical') return 'bg-af-accent-danger-soft text-status-danger'
  if (priority === 'high') return 'bg-af-accent-warning-soft text-status-warning'
  if (priority === 'medium') return 'bg-af-accent-primary-soft text-af-accent-primary'
  return 'bg-af-bg-subtle text-af-text-secondary'
}

function formatPkr(amount) {
  return amount == null ? 'Not entered' : `PKR ${Number(amount).toLocaleString('en-PK')}`
}

function formatScheduledAt(value) {
  if (!value) return 'Not scheduled'
  const parsed = new Date(value)
  return Number.isNaN(parsed.getTime()) ? 'Not scheduled' : parsed.toLocaleString()
}
</script>

<template>
  <section class="min-w-0 overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <div class="flex items-center justify-between border-b border-af-border-subtle px-4 py-3.5">
      <h2 class="text-sm font-semibold text-af-text-primary">{{ title }}</h2>
      <span class="text-[11px] text-af-text-muted">{{ orders.length }} work orders</span>
    </div>

    <div class="flex flex-col gap-2 border-b border-af-border-subtle bg-af-bg-subtle/60 p-3 xl:flex-row xl:items-center">
      <label class="flex h-9 min-w-0 flex-1 items-center gap-2 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-af-text-muted focus-within:border-af-accent-primary">
        <svg viewBox="0 0 20 20" class="h-4 w-4 shrink-0" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
          <circle cx="9" cy="9" r="5.5" />
          <path d="m13.5 13.5 3.5 3.5" stroke-linecap="round" />
        </svg>
        <input
          :value="search"
          type="search"
          placeholder="Search vehicle, work order, mechanic..."
          aria-label="Search work orders"
          class="min-w-0 flex-1 bg-transparent text-xs text-af-text-primary outline-none placeholder:text-af-text-muted"
          @input="emit('update:search', $event.target.value)"
        />
      </label>

      <select
        :value="category"
        aria-label="Filter by service category"
        class="h-9 rounded-lg border border-af-border-strong bg-af-bg-surface px-2.5 text-xs text-af-text-primary outline-none focus:border-af-accent-primary xl:max-w-52"
        @change="emit('update:category', $event.target.value)"
      >
        <option value="">All Service Types</option>
        <option v-for="item in categories" :key="item" :value="item">{{ item }}</option>
      </select>

      <select
        :value="status"
        aria-label="Filter by work order status"
        class="h-9 rounded-lg border border-af-border-strong bg-af-bg-surface px-2.5 text-xs text-af-text-primary outline-none focus:border-af-accent-primary"
        @change="emit('update:status', $event.target.value)"
      >
        <option value="">All Statuses</option>
        <option value="scheduled">Scheduled</option>
        <option value="in_progress">In Progress</option>
        <option value="awaiting_parts">Awaiting Parts</option>
        <option value="completed">Completed</option>
        <option value="cancelled">Cancelled</option>
      </select>

      <select
        :value="priority"
        aria-label="Filter by work order priority"
        class="h-9 rounded-lg border border-af-border-strong bg-af-bg-surface px-2.5 text-xs text-af-text-primary outline-none focus:border-af-accent-primary"
        @change="emit('update:priority', $event.target.value)"
      >
        <option value="">All Priorities</option>
        <option value="critical">Critical</option>
        <option value="high">High</option>
        <option value="medium">Medium</option>
        <option value="low">Low</option>
      </select>

      <button
        type="button"
        class="h-9 shrink-0 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-xs font-medium text-af-text-primary transition hover:bg-af-bg-subtle"
        @click="emit('clear-filters')"
      >
        Reset Filters
      </button>
    </div>

    <div class="overflow-x-auto">
      <table class="w-full min-w-[980px] border-collapse text-left">
        <thead class="bg-af-bg-subtle/80">
          <tr class="border-b border-af-border-subtle text-[10px] font-medium text-af-text-secondary">
            <th class="px-3 py-2.5 first:px-4">Job ID / Vehicle</th>
            <th class="px-3 py-2.5">Service Type</th>
            <th class="px-3 py-2.5">Priority</th>
            <th class="px-3 py-2.5">Assigned Mechanic</th>
            <th class="px-3 py-2.5">Odometer / Scheduled</th>
            <th class="px-3 py-2.5">Estimated Cost</th>
            <th class="px-3 py-2.5">Status</th>
            <th class="px-4 py-2.5">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="order in visibleOrders"
            :key="order.id"
            class="border-b border-af-border-subtle text-[11px] last:border-0 hover:bg-af-bg-subtle/50"
          >
            <td class="px-3 py-3 first:px-4">
              <p class="font-semibold text-af-text-primary">{{ order.work_order_code }} · {{ order.vehicle_name }}</p>
              <p class="mt-0.5 text-[10px] text-af-text-muted">{{ order.vehicle_plate }} · {{ order.vehicle_category }}</p>
            </td>
            <td class="px-3 py-3">
              <p class="font-medium text-af-text-primary">{{ order.category }}</p>
              <p class="mt-0.5 max-w-48 text-[10px] leading-4 text-af-text-muted">{{ order.service_type }}</p>
            </td>
            <td class="px-3 py-3">
              <span class="rounded-full px-2 py-1 text-[10px] font-semibold capitalize" :class="priorityClass(order.priority)">
                {{ order.priority }}
              </span>
            </td>
            <td class="px-3 py-3 text-af-text-secondary">
              {{ order.assigned_mechanic_name || 'Unassigned' }}
            </td>
            <td class="px-3 py-3 text-af-text-secondary">
              <p>{{ order.odometer_km == null ? 'Odometer not recorded' : `${Number(order.odometer_km).toLocaleString()} km` }}</p>
              <p class="mt-0.5 text-[10px] text-af-text-muted">{{ formatScheduledAt(order.scheduled_at) }}</p>
            </td>
            <td class="px-3 py-3 font-medium tabular-nums text-af-text-primary">{{ formatPkr(order.estimated_cost_pkr) }}</td>
            <td class="px-3 py-3">
              <span class="rounded-full px-2 py-1 text-[10px] font-semibold" :class="statusClass(order.status)">
                {{ statusLabel(order.status) }}
              </span>
            </td>
            <td class="px-4 py-3">
              <div class="flex flex-wrap items-center gap-x-2 gap-y-1">
                <button type="button" class="font-medium text-af-accent-primary hover:underline" @click="emit('edit', order)">Update</button>
                <button
                  v-if="!['completed', 'cancelled'].includes(order.status)"
                  type="button"
                  class="font-medium text-status-success hover:underline"
                  @click="emit('complete', order)"
                >
                  Complete
                </button>
                <button type="button" class="font-medium text-status-danger hover:underline" @click="emit('delete', order)">Delete</button>
              </div>
            </td>
          </tr>
          <tr v-if="!visibleOrders.length">
            <td colspan="8" class="px-4 py-10 text-center text-xs text-af-text-muted">
              {{ loading ? 'Loading work orders...' : orders.length ? 'No work orders match these filters.' : 'No work orders have been recorded.' }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <footer class="flex items-center justify-between border-t border-af-border-subtle px-4 py-2.5 text-[11px] text-af-text-muted">
      <span>
        Showing {{ orders.length ? (page - 1) * pageSize + 1 : 0 }}-{{ Math.min(page * pageSize, orders.length) }}
        of {{ orders.length }} work orders
      </span>
      <div class="flex items-center gap-2">
        <button
          type="button"
          class="rounded border border-af-border-subtle bg-af-bg-surface px-2.5 py-1 transition hover:bg-af-bg-subtle disabled:opacity-40"
          :disabled="page <= 1"
          @click="page -= 1"
        >
          Previous
        </button>
        <span>{{ page }} / {{ pageCount }}</span>
        <button
          type="button"
          class="rounded border border-af-border-subtle bg-af-bg-surface px-2.5 py-1 transition hover:bg-af-bg-subtle disabled:opacity-40"
          :disabled="page >= pageCount"
          @click="page += 1"
        >
          Next
        </button>
      </div>
    </footer>
  </section>
</template>
