<script setup>
import { onMounted } from 'vue'
import DataTable from '@/components/common/DataTable.vue'
import CorporateContractForm from '@/components/billing/CorporateContractForm.vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useCorporateStore } from '@/stores/corporateStore'

const corporate = useCorporateStore()
const { pushAlert } = useDynamicAlert()
const columns = [
  { key: 'company_name', label: 'Company', sortable: true },
  { key: 'ntn_number', label: 'NTN' },
  { key: 'contact_user_id', label: 'Contact user', sortable: true },
  { key: 'monthly_km_limit', label: 'Monthly quota (km)', sortable: true },
  { key: 'extra_km_rate', label: 'Overage rate (PKR/km)', sortable: true },
]

onMounted(async () => {
  try {
    await corporate.fetchContracts()
  } catch (error) {
    pushAlert(error.message, 'warning')
  }
})

async function createContract(payload) {
  try {
    await corporate.createContract(payload)
    pushAlert('Corporate contract created.', 'success')
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
}
</script>

<template>
  <section class="page">
    <header class="page-heading">
      <div><p class="eyebrow">B2B LEASING</p><h1>Corporate contracts</h1><p>Manage monthly kilometre quotas, overage, and enterprise customers.</p></div>
    </header>
    <p v-if="corporate.error" class="notice" role="status">{{ corporate.error }}</p>
    <div class="content-grid">
      <div>
        <h2>Contract register</h2>
        <p v-if="corporate.loading" class="muted">Loading contracts…</p>
        <DataTable v-else :columns="columns" :rows="corporate.contracts">
          <template #empty>No corporate contracts are available.</template>
        </DataTable>
      </div>
      <CorporateContractForm @submit="createContract" />
    </div>
    <p class="backend-note">
      Contract creation is available in the current API. The contract-list endpoint is not implemented there yet.
    </p>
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

.notice {
  overflow-wrap: anywhere;
  color: var(--accent-warning);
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

.backend-note {
  font-size: 0.82rem;
}

@media (max-width: 950px) {
  .content-grid {
    grid-template-columns: 1fr;
  }
}
</style>
