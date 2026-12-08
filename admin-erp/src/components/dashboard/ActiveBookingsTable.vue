<script setup>
import { computed, ref } from 'vue'
import DataTable from '@/components/common/DataTable.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import { useDashboardStore } from '@/stores/dashboardStore'

const dashboard = useDashboardStore()
const copy = computed(() => dashboard.content.bookings)
const activeTab = ref(copy.value.tabs[0])
const searchQuery = ref('')
const bookings = computed(() => dashboard.recentBookings)
const columns = computed(() => copy.value.columns.map((column) => {
  if (column.key === 'customer') {
    return {
      ...column,
      value: (row) => row.customer_name ?? row.customer?.name ?? copy.value.unknown,
    }
  }
  if (column.key === 'kycStatus') {
    return { ...column, value: (row) => row.kyc_status ?? row.kycStatus ?? copy.value.unknown }
  }
  if (column.key === 'mtagChallan') {
    return { ...column, value: (row) => mtagAndChallan(row) }
  }
  if (column.key === 'totalAmount') {
    return { ...column, value: (row) => row.total_amount ?? row.total_price ?? row.totalAmount }
  }
  if (column.key === 'tripStatus') {
    return { ...column, value: (row) => row.status ?? row.trip_status ?? copy.value.unknown }
  }
  return column
}))
const filteredBookings = computed(() => {
  const selectedTab = normalizeStatus(activeTab.value)
  const query = searchQuery.value.trim().toLocaleLowerCase()
  return bookings.value.filter((booking) => {
    const status = normalizeStatus(booking.status ?? booking.trip_status)
    const matchesTab = selectedTab === 'all' || status === selectedTab
    const searchable = [
      booking.id,
      booking.booking_code,
      booking.customer_name,
      booking.customer?.name,
      booking.customer_type,
      booking.kyc_status,
      booking.status,
      booking.trip_status,
      booking.vehicle_name,
      booking.destination,
      booking.total_amount,
      booking.total_price,
      booking.mtag_amount,
      booking.challan_amount,
    ].join(' ').toLocaleLowerCase()
    return matchesTab && (!query || searchable.includes(query))
  })
})

function normalizeStatus(value) {
  return String(value || '').trim().toLocaleLowerCase().replace(/[\s-]+/g, '_')
}

function amount(value) {
  if (value === undefined || value === null || value === '') return copy.value.unknown
  const numeric = Number(value)
  return Number.isFinite(numeric)
    ? `${copy.value.currencyPrefix} ${numeric.toLocaleString()}`
    : String(value)
}

function mtagAndChallan(booking) {
  const mtag = booking.mtag_amount ?? booking.mtag ?? booking.mtagAmount
  const challan = booking.challan_amount ?? booking.challan ?? booking.challanAmount
  if (mtag === undefined && challan === undefined) {
    return booking.mtag_challan ?? booking.mtagChallan ?? copy.value.unknown
  }
  return `${amount(mtag)} / ${amount(challan)}`
}
</script>

<template>
  <section class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-surface shadow-sm">
    <header class="flex flex-col gap-3 border-b border-af-border-subtle px-5 py-4 lg:flex-row lg:items-center lg:justify-between">
      <div>
        <h2 class="text-sm font-semibold text-af-text-primary">{{ copy.title }}</h2>
        <p class="mt-1 text-xs text-af-text-muted">{{ copy.subtitle }}</p>
      </div>
      <div class="flex flex-col gap-2 sm:flex-row sm:items-center">
        <input
          v-model="searchQuery"
          type="search"
          class="min-h-9 rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 text-xs text-af-text-primary outline-none placeholder:text-af-text-muted focus:border-af-accent-primary"
          :placeholder="copy.searchPlaceholder"
          :aria-label="copy.searchPlaceholder"
        />
        <div class="flex flex-wrap gap-1">
          <button
            v-for="tab in copy.tabs"
            :key="tab"
            type="button"
            class="rounded-md px-2.5 py-1.5 text-xs font-medium transition"
            :class="activeTab === tab ? 'bg-af-accent-primary-soft text-af-accent-primary' : 'text-af-text-muted hover:bg-af-bg-subtle'"
            @click="activeTab = tab"
          >
            {{ tab }}
          </button>
        </div>
      </div>
    </header>
    <DataTable :columns="columns" :data="filteredBookings" :searchable="false" :page-size="6">
      <template #cell-customer="{ row }">
        <span>{{ row.customer_name ?? row.customer?.name ?? copy.unknown }}</span>
        <span class="mt-0.5 block text-[10px] text-af-text-muted">{{ row.customer_type ?? row.customer?.type ?? copy.customerTypeFallback }}</span>
      </template>
      <template #cell-kycStatus="{ value }">
        <StatusBadge :status="value" />
      </template>
      <template #cell-mtagChallan="{ value }">
        {{ value }}
      </template>
      <template #cell-totalAmount="{ value }">
        {{ amount(value) }}
      </template>
      <template #cell-tripStatus="{ value }">
        <StatusBadge :status="value" />
      </template>
      <template #empty>{{ dashboard.loading ? copy.loading : copy.empty }}</template>
    </DataTable>
    <footer class="border-t border-af-border-subtle px-5 py-3 text-xs text-af-text-muted">
      <span v-if="dashboard.loading" role="status">{{ copy.loading }}</span>
      <span v-else>{{ copy.totalsLabel }} {{ filteredBookings.length }} {{ copy.recordsLabel }}</span>
    </footer>
  </section>
</template>
