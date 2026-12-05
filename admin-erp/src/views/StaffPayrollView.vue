<script setup>
import { onMounted, ref } from 'vue'
import DataTable from '@/components/common/DataTable.vue'
import PayrollSlipModal from '@/components/erp/PayrollSlipModal.vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useWorkshopPayrollStore } from '@/stores/workshopPayrollStore'

const payroll = useWorkshopPayrollStore()
const { pushAlert } = useDynamicAlert()
const modalOpen = ref(false)
const columns = [
  { key: 'employee_name', label: 'Employee', sortable: true },
  { key: 'month', label: 'Month', sortable: true },
  { key: 'gross_pay_pkr', label: 'Gross pay (PKR)', sortable: true },
  { key: 'status', label: 'Status' },
]

onMounted(async () => {
  try {
    await payroll.fetchPayrolls()
  } catch (error) {
    pushAlert(error.message, 'warning')
  }
})

async function generateSlip(payload) {
  try {
    const result = await payroll.generateSalarySlip(payload)
    modalOpen.value = false
    if (result?.download_url) window.open(result.download_url, '_blank', 'noopener')
    pushAlert('Salary slip generated.', 'success')
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
}
</script>

<template>
  <section class="page">
    <header class="page-heading">
      <div><p class="eyebrow">PEOPLE OPERATIONS</p><h1>Staff payroll</h1><p>Review monthly payroll and generate salary slips.</p></div>
      <button class="primary-button" type="button" @click="modalOpen = true">Generate salary slip</button>
    </header>
    <p v-if="payroll.error" class="notice" role="status">{{ payroll.error }}</p>
    <p v-if="payroll.loading" class="muted">Loading payroll…</p>
    <DataTable v-else :columns="columns" :rows="payroll.payrolls">
      <template #empty>No payroll records are available.</template>
    </DataTable>
    <PayrollSlipModal v-model:open="modalOpen" :employees="payroll.payrolls" @generate="generateSlip" />
    <p class="backend-note">Payroll API routes are a frontend integration target and are not implemented in the current backend.</p>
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

.primary-button {
  padding: 0.65rem 0.85rem;
  border: 0;
  border-radius: var(--radius-sm);
  background: var(--accent-primary);
  color: var(--bg-sidebar);
  font-weight: 700;
}

.notice {
  color: var(--accent-warning);
}

.backend-note {
  font-size: 0.82rem;
}

@media (max-width: 560px) {
  .page-heading {
    flex-direction: column;
  }
}
</style>
