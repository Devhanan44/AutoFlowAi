<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useWebSocket } from '@/composables/useWebSocket'
import { useStaffStore } from '@/stores/staffStore'
import StaffFormModal from '@/components/staff/StaffFormModal.vue'
import StaffInspectionPanel from '@/components/staff/StaffInspectionPanel.vue'
import StaffInsightsPanel from '@/components/staff/StaffInsightsPanel.vue'
import StaffKpiRow from '@/components/staff/StaffKpiRow.vue'
import StaffPageHeader from '@/components/staff/StaffPageHeader.vue'
import StaffPayrollHistory from '@/components/staff/StaffPayrollHistory.vue'
import StaffPayrollModal from '@/components/staff/StaffPayrollModal.vue'
import StaffRosterTable from '@/components/staff/StaffRosterTable.vue'
import StaffShiftDrawer from '@/components/staff/StaffShiftDrawer.vue'

const staffStore = useStaffStore()
const { alerts, pushAlert, dismissAlert } = useDynamicAlert()
const { isConnected, lastMessage, error: socketError, connect } = useWebSocket(staffWebSocketUrl())
const formOpen = ref(false)
const editingMember = ref(null)
const shiftOpen = ref(false)
const shiftMember = ref(null)
const inspectionOpen = ref(false)
const inspectionMember = ref(null)
const payrollOpen = ref(false)
const payrollMember = ref(null)
const saving = ref(false)
const busyId = ref(null)
const actionError = ref('')
let refreshTimer = null

function staffWebSocketUrl() {
  const apiBase = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1').replace(/\/+$/, '')
  const customUrl = import.meta.env.VITE_STAFF_WS_URL
  const url = new URL(customUrl || `${apiBase}/staff/ws`, window.location.origin)
  if (!customUrl) url.protocol = url.protocol === 'https:' ? 'wss:' : 'ws:'
  const token = window.localStorage.getItem('access_token')
  if (token) url.searchParams.set('access_token', token)
  return url.toString()
}

async function syncData() {
  actionError.value = ''
  try {
    await staffStore.fetchData()
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Staff data could not be refreshed.'
  }
}

function scrollToRoster() {
  document.getElementById('staff-roster')?.scrollIntoView({ behavior: 'smooth' })
}

onMounted(() => {
  connect()
  syncData()
  refreshTimer = window.setInterval(syncData, 30000)
})

onBeforeUnmount(() => window.clearInterval(refreshTimer))

watch(lastMessage, (message) => {
  if (message?.type === 'staff_snapshot') staffStore.ingestRoster(message.staff)
})

function addStaff() {
  editingMember.value = null
  formOpen.value = true
}

function editStaff(member) {
  editingMember.value = member
  formOpen.value = true
}

async function saveStaff(payload) {
  saving.value = true
  actionError.value = ''
  try {
    if (editingMember.value) await staffStore.updateStaff(editingMember.value.id, payload)
    else await staffStore.createStaff(payload)
    formOpen.value = false
    pushAlert(editingMember.value ? 'Staff profile updated.' : 'Staff member added.', 'success')
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Staff profile could not be saved.'
  } finally {
    saving.value = false
  }
}

function editDuty(member) {
  shiftMember.value = member
  shiftOpen.value = true
}

async function saveDuty(payload) {
  saving.value = true
  actionError.value = ''
  try {
    await staffStore.updateDuty(shiftMember.value.id, payload)
    shiftOpen.value = false
    pushAlert('Duty status and assignments updated.', 'success')
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Duty assignment could not be updated.'
  } finally {
    saving.value = false
  }
}

function inspectMember(member) {
  inspectionMember.value = member
  inspectionOpen.value = true
}

async function saveInspection(payload) {
  saving.value = true
  actionError.value = ''
  try {
    await staffStore.submitInspection(payload)
    inspectionOpen.value = false
    pushAlert('Four-side vehicle inspection saved.', 'success')
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Vehicle inspection could not be saved.'
  } finally {
    saving.value = false
  }
}

async function saveMaintenance(payload) {
  saving.value = true
  actionError.value = ''
  try {
    await staffStore.submitMaintenance(payload)
    inspectionOpen.value = false
    pushAlert('Workshop service logged and parts deducted.', 'success')
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Workshop service could not be saved.'
  } finally {
    saving.value = false
  }
}

function openPayroll(member = null) {
  payrollMember.value = member
  payrollOpen.value = true
}

async function generatePayroll(payload) {
  saving.value = true
  actionError.value = ''
  try {
    const record = await staffStore.generateSalarySlip(payload)
    await staffStore.downloadSalarySlip(record.pdf_url)
    payrollOpen.value = false
    pushAlert('Salary slip generated and downloaded.', 'success')
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Salary slip could not be generated.'
  } finally {
    saving.value = false
  }
}

async function downloadPayroll(record) {
  try {
    await staffStore.downloadSalarySlip(record.pdf_url, `salary-slip-${record.employee_id}-${record.month}.pdf`)
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Salary slip could not be downloaded.'
  }
}

async function deactivateStaff(member) {
  if (!window.confirm(`Deactivate ${member.full_name}? They will be removed from the active roster.`)) return
  busyId.value = member.id
  actionError.value = ''
  try {
    await staffStore.updateStaff(member.id, { active: false })
    pushAlert('Staff account deactivated.', 'success')
  } catch (error) {
    actionError.value = error instanceof Error ? error.message : 'Staff member could not be deactivated.'
  } finally {
    busyId.value = null
  }
}
</script>

<template>
  <section class="grid gap-4">
    <div v-if="alerts.length" class="fixed right-4 top-20 z-[90] grid w-[min(24rem,calc(100vw-2rem))] gap-2">
      <div v-for="alert in alerts" :key="alert.id" class="flex items-start justify-between gap-3 rounded-lg border border-af-border-subtle bg-af-bg-card px-4 py-3 text-sm text-af-text-primary shadow-lg">
        <span>{{ alert.message }}</span><button type="button" class="font-semibold text-af-text-muted" aria-label="Dismiss notification" @click="dismissAlert(alert.id)">×</button>
      </div>
    </div>
    <StaffPageHeader
      :last-updated="staffStore.lastUpdated"
      :loading="staffStore.loading"
      :connected="isConnected"
      @sync="syncData"
      @add="addStaff"
    />
    <p v-if="staffStore.error || actionError || socketError" class="rounded-lg border border-af-accent-warning/30 bg-af-accent-warning-soft px-4 py-3 text-sm text-af-text-primary" role="alert">{{ actionError || staffStore.error || socketError }}</p>
    <StaffKpiRow :kpis="staffStore.kpis" />
    <div class="grid items-start gap-4 xl:grid-cols-[minmax(0,1.8fr)_minmax(260px,0.72fr)]">
      <StaffRosterTable
        :staff="staffStore.staff"
        :vehicles="staffStore.vehicles"
        :loading="staffStore.loading"
        :busy-id="busyId"
        @edit="editStaff"
        @shift="editDuty"
        @inspection="inspectMember"
        @payroll="openPayroll"
        @deactivate="deactivateStaff"
      />
      <StaffInsightsPanel :staff="staffStore.staff" @add="addStaff" @payroll="openPayroll()" @roster="scrollToRoster" />
    </div>
    <StaffPayrollHistory :payroll="staffStore.payroll" @download="downloadPayroll" />
    <StaffFormModal v-model:open="formOpen" :member="editingMember" :saving="saving" @save="saveStaff" />
    <StaffShiftDrawer v-model:open="shiftOpen" :member="shiftMember" :trips="staffStore.trips" :vehicles="staffStore.vehicles" :saving="saving" @save="saveDuty" />
    <StaffInspectionPanel v-model:open="inspectionOpen" :member="inspectionMember" :vehicles="staffStore.vehicles" :parts="staffStore.parts" :saving="saving" @save-inspection="saveInspection" @save-maintenance="saveMaintenance" />
    <StaffPayrollModal v-model:open="payrollOpen" :staff="staffStore.staff" :member="payrollMember" :saving="saving" @generate="generatePayroll" />
  </section>
</template>
