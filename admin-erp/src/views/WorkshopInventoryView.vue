<script setup>
import { onMounted } from 'vue'
import DataTable from '@/components/common/DataTable.vue'
import SparePartForm from '@/components/erp/SparePartForm.vue'
import MaintenanceLogForm from '@/components/erp/MaintenanceLogForm.vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useWorkshopPayrollStore } from '@/stores/workshopPayrollStore'
import { useStaffStore } from '@/stores/staffStore'

const workshop = useWorkshopPayrollStore()
const staff = useStaffStore()
const { pushAlert } = useDynamicAlert()
const columns = [
  { key: 'name', label: 'Part', sortable: true },
  { key: 'sku', label: 'SKU', sortable: true },
  { key: 'quantity', label: 'In stock', sortable: true },
  { key: 'low_stock_threshold', label: 'Low-stock threshold', sortable: true },
  { key: 'unit_cost_pkr', label: 'Unit cost (PKR)', sortable: true },
]

onMounted(async () => {
  const results = await Promise.allSettled([workshop.fetchParts(), staff.fetchStaff()])
  results.filter((result) => result.status === 'rejected').forEach((result) => pushAlert(result.reason.message, 'warning'))
})

async function createPart(payload) {
  try {
    const existing = workshop.parts.find((part) => part.sku.toUpperCase() === payload.sku.trim().toUpperCase())
    if (existing) {
      await workshop.restockPart(existing.id, payload.quantity)
      pushAlert('Spare part stock restocked.', 'success')
    } else {
      await workshop.createPart(payload)
      pushAlert('Spare part added.', 'success')
    }
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
}

async function logMaintenance(payload) {
  try {
    await workshop.logMaintenance(payload)
    pushAlert('Maintenance log saved.', 'success')
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
}
</script>

<template>
  <section class="page">
    <header class="page-heading">
      <div><p class="eyebrow">WORKSHOP OPERATIONS</p><h1>Inventory & maintenance</h1><p>Track parts stock, thresholds, and vehicle service history.</p></div>
    </header>
    <p v-if="workshop.error" class="notice" role="status">{{ workshop.error }}</p>
    <div class="content-grid">
      <div>
        <h2>Spare parts</h2>
        <p v-if="workshop.loading" class="muted">Loading inventory…</p>
        <DataTable v-else :columns="columns" :rows="workshop.parts">
          <template #empty>No parts are registered.</template>
        </DataTable>
      </div>
      <div class="forms">
        <SparePartForm @submit="createPart" />
        <MaintenanceLogForm :staff="staff.staff" @submit="logMaintenance" />
      </div>
    </div>
  </section>
</template>

<style scoped>
.page {
  display: grid;
  gap: 1.3rem;
}

.page-heading h1,
.page-heading p {
  margin: 0;
}

h1 {
  margin: 0.3rem 0 !important;
  font-size: clamp(1.8rem, 3vw, 2.4rem);
}

.page-heading p:not(.eyebrow),
.muted,
.backend-note {
  color: var(--text-muted);
}

.eyebrow {
  margin: 0;
  color: var(--accent-primary);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.13em;
}

.content-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.5fr) minmax(18rem, 0.7fr);
  align-items: start;
  gap: 1rem;
}

h2 {
  margin-top: 0;
}

.forms {
  display: grid;
  gap: 1rem;
}

.notice {
  color: var(--accent-warning);
}

@media (max-width: 950px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
}
</style>
