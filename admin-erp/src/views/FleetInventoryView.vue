<script setup>
import { computed, onMounted, ref } from 'vue'
import DataTable from '@/components/common/DataTable.vue'
import StatusBadge from '@/components/common/StatusBadge.vue'
import VehicleFormModal from '@/components/fleet/VehicleFormModal.vue'
import VehicleStatusFilter from '@/components/fleet/VehicleStatusFilter.vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useFleetStore } from '@/stores/fleetStore'

const fleet = useFleetStore()
const { pushAlert } = useDynamicAlert()
const modalOpen = ref(false)
const saving = ref(false)
const selectedVehicle = ref(null)
const filters = ref({ search: '', status: '', category: '' })
const columns = [
  { key: 'name', label: 'Vehicle', sortable: true },
  { key: 'plate_number', label: 'Plate', sortable: true },
  { key: 'category', label: 'Category' },
  { key: 'seats', label: 'Seats', sortable: true },
  { key: 'base_rate_per_day', label: 'Daily rate (PKR)', sortable: true },
  { key: 'status', label: 'Status' },
]
const filteredVehicles = computed(() => {
  const search = filters.value.search.toLocaleLowerCase()
  return fleet.vehicles.filter((vehicle) => {
    const matchesSearch = !search || `${vehicle.name} ${vehicle.plate_number}`.toLocaleLowerCase().includes(search)
    const matchesStatus = !filters.value.status || vehicle.status === filters.value.status
    const matchesCategory =
      !filters.value.category || vehicle.category?.toLocaleLowerCase().includes(filters.value.category.toLocaleLowerCase())
    return matchesSearch && matchesStatus && matchesCategory
  })
})

onMounted(async () => {
  try {
    await fleet.fetchVehicles()
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
})

function openCreate() {
  selectedVehicle.value = null
  modalOpen.value = true
}

function openEdit(vehicle) {
  selectedVehicle.value = vehicle
  modalOpen.value = true
}

async function saveVehicle(payload) {
  saving.value = true
  try {
    if (selectedVehicle.value) await fleet.updateVehicle(selectedVehicle.value.id, payload)
    else await fleet.createVehicle(payload)
    modalOpen.value = false
    pushAlert('Vehicle saved successfully.', 'success')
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
      <div><p class="eyebrow">FLEET MANAGEMENT</p><h1>Vehicle inventory</h1><p>Manage vehicle records, rates, and availability.</p></div>
      <button class="primary-button" type="button" @click="openCreate">Add vehicle</button>
    </header>
    <VehicleStatusFilter v-model="filters" />
    <p v-if="fleet.error" class="error" role="alert">{{ fleet.error }}</p>
    <p v-if="fleet.loading" class="muted">Loading fleet…</p>
    <DataTable v-else :columns="columns" :rows="filteredVehicles" searchable>
      <template #cell-status="{ value }"><StatusBadge :status="value" /></template>
      <template #actions="{ row }"><button class="edit-button" type="button" @click="openEdit(row)">Edit</button></template>
      <template #empty>No vehicles match these filters.</template>
    </DataTable>
    <VehicleFormModal
      v-model:open="modalOpen"
      :vehicle="selectedVehicle"
      :saving="saving"
      @submit="saveVehicle"
    />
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

.primary-button,
.edit-button {
  padding: 0.65rem 0.85rem;
  border: 0;
  border-radius: var(--radius-sm);
  background: var(--accent-primary);
  color: var(--bg-sidebar);
  font-weight: 700;
}

.edit-button {
  background: var(--bg-raised);
  color: var(--text-primary);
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
