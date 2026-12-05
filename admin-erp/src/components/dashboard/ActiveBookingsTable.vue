<script setup>
import { computed, ref } from 'vue'
import DataTable from '@/components/common/DataTable.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import { useDashboardStore } from '@/stores/dashboardStore'

const dashboard = useDashboardStore()
const activeTab = ref('All')
const tabs = ['All', 'On Trip', 'Approved', 'Pending']
const filteredBookings = computed(() => {
  if (activeTab.value === 'All') return dashboard.bookings
  return dashboard.bookings.filter(
    (booking) => String(booking.status).toLowerCase().replaceAll(' ', '_') === activeTab.value.toLowerCase().replaceAll(' ', '_'),
  )
})
const columns = [
  { key: 'booking_code', label: 'Booking ID', sortable: true },
  { key: 'customer', label: 'Customer', sortable: true },
  { key: 'kycStatus', label: 'KYC Status' },
  { key: 'mtagChallan', label: 'M-Tag / Challan' },
  { key: 'totalAmount', label: 'Total Amount', sortable: true },
  { key: 'tripStatus', label: 'Trip Status' },
]
</script>

<template>
  <section class="overflow-hidden rounded-[4px] border border-af-border-subtle bg-af-bg-surface">
    <header class="flex min-h-12 items-center justify-between border-b border-af-border-subtle px-4">
      <div>
        <h2 class="text-[11px] font-semibold">Active Booking Activity & Verification</h2>
        <p class="mt-0.5 text-[8px] text-af-text-muted">Live booking, settlement, and operational details</p>
      </div>
      <div class="flex items-center gap-2">
        <button v-for="tab in tabs" :key="tab" type="button" class="rounded px-2 py-1 text-[8px]" :class="activeTab === tab ? 'bg-af-accent-primary/10 text-af-accent-primary' : 'text-af-text-muted'" @click="activeTab = tab">
          {{ tab }}
        </button>
      </div>
    </header>
    <DataTable :columns="columns" :data="filteredBookings" :searchable="false" :page-size="6">
      <template #cell-customer="{ row }">
        <p class="font-medium">{{ row.customer_name ?? row.customer?.name ?? '—' }}</p>
        <p class="mt-0.5 text-[8px] text-af-text-muted">{{ row.customer_type ?? row.customer?.type ?? '—' }}</p>
      </template>
      <template #cell-kycStatus="{ row }">
        <StatusBadge :status="row.kyc_status ?? row.kycStatus ?? 'pending'" />
      </template>
      <template #cell-mtagChallan="{ row }">
        {{ row.mtag_challan ?? row.mtagChallan ?? '—' }}
      </template>
      <template #cell-totalAmount="{ row }">
        {{ row.total_amount ?? row.total_price ?? '—' }}
      </template>
      <template #cell-tripStatus="{ row }">
        <StatusBadge :status="row.status" />
      </template>
      <template #empty>No active booking records available.</template>
    </DataTable>
  </section>
</template>
