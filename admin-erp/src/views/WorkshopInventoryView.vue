<script setup>
import { nextTick, onMounted, ref } from 'vue'
import WorkshopActionDrawer from '@/components/workshop/WorkshopActionDrawer.vue'
import WorkshopHeader from '@/components/workshop/WorkshopHeader.vue'
import WorkshopKpiRow from '@/components/workshop/WorkshopKpiRow.vue'
import WorkshopSecondaryPanel from '@/components/workshop/WorkshopSecondaryPanel.vue'
import WorkshopSideCards from '@/components/workshop/WorkshopSideCards.vue'
import SparePartsTable from '@/components/workshop/SparePartsTable.vue'
import WorkshopTabs from '@/components/workshop/WorkshopTabs.vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useStaffStore } from '@/stores/staffStore'
import { useWorkshopPayrollStore } from '@/stores/workshopPayrollStore'

const workshop = useWorkshopPayrollStore()
const staff = useStaffStore()
const { pushAlert } = useDynamicAlert()
const activeTab = ref('inventory')
const drawerOpen = ref(false)
const drawerMode = ref('')
const selectedPart = ref(null)

onMounted(async () => {
  const tasks = [
    ['inventory', workshop.fetchParts],
    ['mechanics', staff.fetchStaff],
    ['vehicles', staff.fetchVehicles],
    ['maintenance jobs', workshop.fetchMaintenanceLogs],
    ['stock deductions', workshop.fetchDeductions],
  ]
  const results = await Promise.allSettled(tasks.map(([, load]) => load()))
  results.forEach((result, index) => {
    if (result.status === 'rejected') {
      const error = result.reason instanceof Error ? result.reason.message : String(result.reason)
      pushAlert(`Could not load workshop ${tasks[index][0]}: ${error}`, 'warning')
    }
  })
})

function openDrawer(mode, part = null) {
  drawerMode.value = mode
  selectedPart.value = part
  drawerOpen.value = true
}

async function handleAction({ mode, payload }) {
  try {
    if (mode === 'add') {
      const existing = workshop.parts.find((part) => part.sku.toUpperCase() === payload.sku.toUpperCase())
      if (existing) {
        if (payload.quantity < 1) throw new Error('Enter a quantity greater than zero to restock this existing SKU.')
        await workshop.restockPart(existing.id, payload.quantity)
        pushAlert('Existing spare part stock restocked.', 'success')
      } else {
        await workshop.createPart(payload)
        pushAlert('Spare part added.', 'success')
      }
    } else if (mode === 'edit') {
      await workshop.updatePart(selectedPart.value.id, payload)
      pushAlert('Spare part updated.', 'success')
    } else if (mode === 'restock') {
      await workshop.restockPart(selectedPart.value.id, payload.quantity)
      pushAlert('Spare part stock restocked.', 'success')
    } else if (mode === 'issue') {
      await workshop.issuePart(selectedPart.value.id, payload.quantity, payload.reason)
      pushAlert('Stock issue recorded.', 'success')
      const refreshResult = await Promise.allSettled([workshop.fetchDeductions()])
      if (refreshResult[0].status === 'rejected') {
        const error = refreshResult[0].reason instanceof Error ? refreshResult[0].reason.message : String(refreshResult[0].reason)
        pushAlert(`Stock was issued, but deduction history could not be refreshed: ${error}`, 'warning')
      }
    } else if (mode === 'audit') {
      const part = workshop.parts.find((item) => String(item.id) === String(payload.part_id))
      if (!part) throw new Error('The selected spare part is no longer available.')
      await workshop.updatePart(part.id, { ...part, quantity: payload.quantity })
      pushAlert('Stock audit saved.', 'success')
    } else if (mode === 'new-job') {
      await workshop.logMaintenance(payload)
      pushAlert('Job card created and allocated stock deducted.', 'success')
      const results = await Promise.allSettled([
        workshop.fetchParts(),
        workshop.fetchMaintenanceLogs(),
        workshop.fetchDeductions(),
      ])
      results.forEach((result) => {
        if (result.status === 'rejected') {
          const error = result.reason instanceof Error ? result.reason.message : String(result.reason)
          pushAlert(`Job card was created, but workshop data could not refresh: ${error}`, 'warning')
        }
      })
    } else if (mode === 'export') {
      drawerOpen.value = false
      await nextTick()
      window.print()
      return
    }
    drawerOpen.value = false
  } catch (error) {
    pushAlert(error instanceof Error ? error.message : 'Workshop action could not be completed.', 'danger')
  }
}
</script>

<template>
  <section class="workshop-page grid gap-4">
    <WorkshopHeader
      @add-part="openDrawer('add')"
      @new-job="openDrawer('new-job')"
      @stock-audit="openDrawer('audit')"
      @export="openDrawer('export')"
    />

    <p v-if="workshop.error" class="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-xs text-red-800" role="status">{{ workshop.error }}</p>

    <WorkshopKpiRow :parts="workshop.parts" :maintenance-logs="workshop.maintenanceLogs" :deductions="workshop.deductions" />
    <WorkshopTabs :active-tab="activeTab" @change="activeTab = $event" />

    <div v-if="activeTab === 'inventory'" class="grid min-w-0 items-start gap-3 xl:grid-cols-[minmax(0,1fr)_17.25rem]">
      <SparePartsTable
        :parts="workshop.parts"
        :maintenance-logs="workshop.maintenanceLogs"
        :loading="workshop.loading"
        @action="({ type, part }) => openDrawer(type, part)"
      />
      <WorkshopSideCards
        :parts="workshop.parts"
        :maintenance-logs="workshop.maintenanceLogs"
        :deductions="workshop.deductions"
      />
    </div>
    <WorkshopSecondaryPanel
      v-else
      :active-tab="activeTab"
      :maintenance-logs="workshop.maintenanceLogs"
      :parts="workshop.parts"
      :staff="staff.staff"
      :vehicles="staff.vehicles"
      @new-job="openDrawer('new-job')"
      @restock="openDrawer('restock', $event)"
    />

    <WorkshopActionDrawer
      v-model:open="drawerOpen"
      :mode="drawerMode"
      :part="selectedPart"
      :parts="workshop.parts"
      :staff="staff.staff"
      @submit="handleAction"
    />
  </section>
</template>

<style scoped>
@media print {
  .workshop-page {
    gap: 0.75rem;
  }

  .workshop-page :deep(button),
  .workshop-page :deep(nav),
  .workshop-page :deep(input),
  .workshop-page :deep(select) {
    display: none !important;
  }
}
</style>
