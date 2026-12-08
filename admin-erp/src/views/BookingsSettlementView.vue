<script setup>
import { onMounted, ref } from 'vue'
import DataTable from '@/components/common/DataTable.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import TollChallanForm from '@/components/billing/TollChallanForm.vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useBookingsStore } from '@/stores/bookingsStore'

const bookingsStore = useBookingsStore()
const { pushAlert } = useDynamicAlert()
const selectedBookingId = ref('')
const saving = ref(false)
const columns = [
  { key: 'booking_code', label: 'Booking', sortable: true },
  { key: 'user_id', label: 'Customer ID', sortable: true },
  { key: 'vehicle_id', label: 'Vehicle ID', sortable: true },
  { key: 'pickup_date', label: 'Pickup', sortable: true },
  { key: 'destination', label: 'Destination' },
  { key: 'status', label: 'Status' },
  { key: 'total_price', label: 'Total (PKR)', sortable: true },
]

onMounted(async () => {
  try {
    await bookingsStore.fetchBookings()
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
})

async function updateStatus(booking, status) {
  try {
    const payload = { status }
    if (status === 'completed' && booking.start_odometer_km != null) {
      payload.end_odometer_km = booking.end_odometer_km ?? undefined
    }
    await bookingsStore.updateBookingStatus(booking.id, payload)
    pushAlert(`Booking ${booking.booking_code} updated to ${status}.`, 'success')
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
}

async function attachCharges({ bookingId, payload }) {
  saving.value = true
  try {
    await bookingsStore.attachTollAndChallan(bookingId, payload)
    pushAlert('Toll and challan charges attached.', 'success')
  } catch (error) {
    pushAlert(error.message, 'danger')
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <section class="page">
    <header class="page-heading">
      <div><p class="eyebrow">TRIPS & SETTLEMENT</p><h1>Bookings</h1><p>Review trip status and attach toll or challan charges.</p></div>
      <button type="button" :disabled="bookingsStore.loading" @click="bookingsStore.fetchBookings">Refresh</button>
    </header>
    <p v-if="bookingsStore.error" class="error" role="alert">{{ bookingsStore.error }}</p>
    <p v-if="bookingsStore.loading" class="muted">Loading bookings…</p>
    <DataTable v-else :columns="columns" :rows="bookingsStore.bookings">
      <template #cell-status="{ value }"><StatusBadge :status="value" /></template>
      <template #actions="{ row }">
        <div class="actions">
          <select :value="row.status" aria-label="Update booking status" @change="updateStatus(row, $event.target.value)">
            <option value="pending">Pending</option>
            <option value="approved">Approved</option>
            <option value="on_trip">On trip</option>
            <option value="completed">Completed</option>
            <option value="cancelled">Cancelled</option>
          </select>
          <button type="button" @click="selectedBookingId = row.id">Charges</button>
        </div>
      </template>
    </DataTable>
    <div class="charge-panel">
      <TollChallanForm :booking-id="selectedBookingId" :saving="saving" @submit="attachCharges" />
    </div>
  </section>
</template>

<style scoped>
.page {
  display: grid;
  gap: 1.3rem;
}

.page-heading {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

h1,
.page-heading p {
  margin: 0;
}

h1 {
  margin: 0.3rem 0;
  font-size: clamp(1.8rem, 3vw, 2.4rem);
}

.page-heading p:not(.eyebrow),
.muted {
  color: var(--text-muted);
}

.eyebrow {
  margin: 0;
  color: var(--accent-primary);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.13em;
}

.page-heading button,
.actions button {
  padding: 0.55rem 0.7rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-raised);
  color: var(--text-primary);
}

.actions {
  display: flex;
  gap: 0.4rem;
}

select {
  max-width: 8rem;
  padding: 0.45rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-app);
  color: var(--text-primary);
}

.charge-panel {
  max-width: 36rem;
}

.error {
  color: var(--accent-danger);
}

@media (max-width: 560px) {
  .page-heading {
    flex-direction: column;
  }
}
</style>
