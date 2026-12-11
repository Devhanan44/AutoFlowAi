<script setup>
import { toRef } from 'vue'
import VehicleYieldRow from '@/components/reports/VehicleYieldRow.vue'
import {
  useVehicleYieldFilter,
  VEHICLE_STATUSES,
} from '@/composables/useVehicleYieldFilter'

const props = defineProps({
  vehicles: { type: Array, required: true },
})

const {
  searchQuery,
  selectedCategory,
  selectedStatus,
  highYieldOnly,
  categories,
  sortKey,
  sortDirection,
  page,
  filteredVehicles,
  paginatedVehicles,
  pageCount,
  toggleSort,
  resetFilters,
} = useVehicleYieldFilter(toRef(props, 'vehicles'), 5)

const columns = [
  { key: 'vehicle', label: 'Vehicle / Plate' },
  { key: 'category', label: 'Category' },
  { key: 'trips', label: 'Trips' },
  { key: 'utilization', label: 'Utilization' },
  { key: 'grossRevenue', label: 'Booking Value' },
  { key: 'netProfit', label: 'After Recorded Costs' },
  { key: 'status', label: 'Status' },
]
</script>

<template>
  <section class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <div class="flex items-center justify-between border-b border-af-border-subtle px-5 py-4">
      <h2 class="text-sm font-semibold text-af-text-primary">Vehicle Booking Value &amp; Utilization</h2>
      <span class="text-[11px] text-af-text-muted">{{ filteredVehicles.length }} vehicles</span>
    </div>

    <div class="flex flex-col gap-2 border-b border-af-border-subtle bg-af-bg-subtle/60 p-3 print:hidden sm:flex-row sm:items-center">
      <label class="flex h-9 min-w-0 flex-1 items-center gap-2 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-af-text-muted focus-within:border-af-accent-primary">
        <svg
          width="16"
          height="16"
          viewBox="0 0 20 20"
          class="h-4 w-4 shrink-0"
          fill="none"
          stroke="currentColor"
          stroke-width="1.8"
          aria-hidden="true"
        >
          <circle cx="9" cy="9" r="5.5" />
          <path d="m13.5 13.5 3.5 3.5" stroke-linecap="round" />
        </svg>
        <input
          v-model="searchQuery"
          type="search"
          placeholder="Search vehicle, plate, or category..."
          aria-label="Search vehicle, plate, or category"
          class="min-w-0 flex-1 bg-transparent text-xs text-af-text-primary outline-none placeholder:text-af-text-muted"
        />
      </label>

      <select
        v-model="selectedCategory"
        aria-label="Filter by vehicle category"
        class="h-9 shrink-0 rounded-lg border border-af-border-strong bg-af-bg-surface px-2.5 text-xs text-af-text-primary outline-none focus:border-af-accent-primary sm:w-44"
      >
        <option value="">All Categories</option>
        <option v-for="category in categories" :key="category" :value="category">
          {{ category }}
        </option>
      </select>

      <select
        v-model="selectedStatus"
        aria-label="Filter by vehicle status"
        class="h-9 shrink-0 rounded-lg border border-af-border-strong bg-af-bg-surface px-2.5 text-xs text-af-text-primary outline-none focus:border-af-accent-primary sm:w-36"
      >
        <option value="">All Statuses</option>
        <option v-for="status in VEHICLE_STATUSES" :key="status" :value="status">
          {{ status }}
        </option>
      </select>

      <button
        type="button"
        class="h-9 shrink-0 rounded-lg border px-3 text-xs font-medium transition"
        :class="
          highYieldOnly
            ? 'border-af-accent-primary bg-af-accent-primary-soft text-af-accent-primary'
            : 'border-af-border-strong bg-af-bg-surface text-af-text-primary hover:bg-af-bg-subtle'
        "
        :aria-pressed="highYieldOnly"
        title="Filter high-utilization vehicles (85%+)"
        @click="highYieldOnly = !highYieldOnly"
      >
        + Filter
      </button>
    </div>

    <div class="overflow-x-auto">
      <table class="w-full min-w-[700px] border-collapse text-left">
        <thead class="bg-af-bg-subtle/80">
          <tr class="border-b border-af-border-subtle text-[11px] font-medium text-af-text-secondary">
            <th
              v-for="col in columns"
              :key="col.key"
              class="whitespace-nowrap px-3 py-2.5 first:px-4 last:px-4"
            >
              <button
                type="button"
                class="inline-flex items-center gap-1 transition hover:text-af-text-primary"
                @click="toggleSort(col.key)"
              >
                <span>{{ col.label }}</span>
                <span v-if="sortKey === col.key" class="text-[10px] text-af-accent-primary">
                  {{ sortDirection === 'asc' ? '↑' : '↓' }}
                </span>
              </button>
            </th>
          </tr>
        </thead>
        <tbody>
          <VehicleYieldRow
            v-for="row in paginatedVehicles"
            :key="row.id"
            :item="row"
          />
          <tr v-if="!paginatedVehicles.length">
            <td colspan="7" class="px-4 py-8 text-center text-xs text-af-text-muted">
              No vehicles match the active filters.
              <button
                type="button"
                class="ml-2 font-medium text-af-accent-primary hover:underline"
                @click="resetFilters"
              >
                Reset filters
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="pageCount > 1" class="flex items-center justify-between border-t border-af-border-subtle px-4 py-2.5 text-[11px] text-af-text-muted">
      <span>Page {{ page }} of {{ pageCount }}</span>
      <div class="flex items-center gap-1.5">
        <button
          type="button"
          class="rounded border border-af-border-subtle bg-af-bg-surface px-2.5 py-1 font-medium text-af-text-secondary transition hover:bg-af-bg-subtle disabled:opacity-40"
          :disabled="page <= 1"
          @click="page -= 1"
        >
          Previous
        </button>
        <button
          type="button"
          class="rounded border border-af-border-subtle bg-af-bg-surface px-2.5 py-1 font-medium text-af-text-secondary transition hover:bg-af-bg-subtle disabled:opacity-40"
          :disabled="page >= pageCount"
          @click="page += 1"
        >
          Next
        </button>
      </div>
    </div>
  </section>
</template>
