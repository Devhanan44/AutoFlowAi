<script setup>
import { onMounted, ref } from 'vue'
import ExportReportModal from '@/components/reports/ExportReportModal.vue'
import QuickExportCard from '@/components/reports/QuickExportCard.vue'
import ReportsHeader from '@/components/reports/ReportsHeader.vue'
import ReportsKpiRow from '@/components/reports/ReportsKpiRow.vue'
import ReportsSecondaryPanel from '@/components/reports/ReportsSecondaryPanel.vue'
import ReportsTabs from '@/components/reports/ReportsTabs.vue'
import RevenueExpenseChartCard from '@/components/reports/RevenueExpenseChartCard.vue'
import ScheduleReportModal from '@/components/reports/ScheduleReportModal.vue'
import SegmentBreakdownCard from '@/components/reports/SegmentBreakdownCard.vue'
import VehicleYieldTable from '@/components/reports/VehicleYieldTable.vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useReportExport } from '@/composables/useReportExport'
import { useReportsStore } from '@/stores/reportsStore'

const reportsStore = useReportsStore()
const { alerts, pushAlert, dismissAlert } = useDynamicAlert()
const { exportComplianceReport, exportFullReport } = useReportExport()

const scheduleOpen = ref(false)
const exportOpen = ref(false)

onMounted(() => {
  void reportsStore.syncReports()
})

async function handleComplianceExport({ reportId, format }) {
  try {
    const message = await exportComplianceReport(reportId, format, reportsStore.dateRange)
    pushAlert(message, 'success')
  } catch (error) {
    pushAlert(error instanceof Error ? error.message : 'Report export failed.', 'danger')
  }
}

async function handleFullExport(options) {
  try {
    const message = await exportFullReport(options, reportsStore.dateRange)
    pushAlert(message, 'success')
  } catch (error) {
    pushAlert(error instanceof Error ? error.message : 'Report export failed.', 'danger')
  }
}

async function handleCreateSchedule(payload) {
  try {
    await reportsStore.addScheduledReport(payload)
    pushAlert(`Saved schedule "${payload.title}" (${payload.format}).`, 'success')
  } catch (error) {
    pushAlert(error instanceof Error ? error.message : 'Report schedule could not be saved.', 'danger')
  }
}

async function handleScheduleAction(action, id) {
  try {
    if (action === 'toggle') await reportsStore.toggleScheduledReport(id)
    else await reportsStore.removeScheduledReport(id)
  } catch (error) {
    pushAlert(error instanceof Error ? error.message : 'Schedule update failed.', 'danger')
  }
}
</script>

<template>
  <section class="grid gap-4">
    <div v-if="alerts.length" class="fixed right-4 top-20 z-[90] grid w-[min(24rem,calc(100vw-2rem))] gap-2 print:hidden">
      <div
        v-for="alert in alerts"
        :key="alert.id"
        class="flex items-start justify-between gap-3 rounded-lg border border-af-border-subtle bg-af-bg-card px-4 py-3 text-sm text-af-text-primary shadow-lg"
      >
        <span>{{ alert.message }}</span>
        <button
          type="button"
          class="font-semibold text-af-text-muted hover:text-af-text-primary"
          aria-label="Dismiss notification"
          @click="dismissAlert(alert.id)"
        >
          ×
        </button>
      </div>
    </div>

    <ReportsHeader
      :date-range="reportsStore.dateRange"
      :syncing="reportsStore.syncing"
      :is-live="reportsStore.isLiveData"
      :has-error="Boolean(reportsStore.error)"
      @update:date-range="reportsStore.setDateRange($event)"
      @sync="reportsStore.syncReports()"
      @open-schedule="scheduleOpen = true"
      @open-export="exportOpen = true"
    />

    <p
      v-if="reportsStore.error"
      class="rounded-lg border border-af-accent-danger/25 bg-af-accent-danger-soft px-4 py-3 text-sm text-status-danger"
      role="alert"
    >
      {{ reportsStore.error }}
    </p>
    <p v-else-if="reportsStore.loading && !reportsStore.overview" class="rounded-lg border border-af-border-subtle bg-af-bg-card px-4 py-6 text-center text-sm text-af-text-muted" role="status">
      Loading live reports…
    </p>

    <template v-if="reportsStore.overview">
      <ReportsKpiRow :cards="reportsStore.kpiCards" />

      <ReportsTabs
        :active-tab="reportsStore.activeTab"
        @change="reportsStore.setActiveTab($event)"
      />

      <template v-if="reportsStore.activeTab === 'revenue-utilization'">
        <div class="reports-split-grid min-w-0">
          <RevenueExpenseChartCard :series="reportsStore.monthlyRevenueExpense" />
          <SegmentBreakdownCard :breakdown="reportsStore.segmentBreakdown" />
        </div>

        <div class="reports-split-grid min-w-0 items-start">
          <VehicleYieldTable :vehicles="reportsStore.vehicleYields" />
          <QuickExportCard
            :reports="reportsStore.complianceReports"
            @export-item="handleComplianceExport"
          />
        </div>
      </template>

      <ReportsSecondaryPanel
        v-else
        :active-tab="reportsStore.activeTab"
        :b2b-contracts="reportsStore.b2bContracts"
        :segment-breakdown="reportsStore.segmentBreakdown"
        :vehicle-yields="reportsStore.vehicleYields"
        :toll-challan-ledger="reportsStore.tollChallanLedger"
        :scheduled-reports="reportsStore.scheduledReports"
        :compliance-reports="reportsStore.complianceReports"
        @toggle-schedule="handleScheduleAction('toggle', $event)"
        @remove-schedule="handleScheduleAction('remove', $event)"
        @open-schedule="scheduleOpen = true"
        @export-item="handleComplianceExport"
      />
    </template>

    <ScheduleReportModal
      v-model:open="scheduleOpen"
      @submit="handleCreateSchedule"
    />

    <ExportReportModal
      v-model:open="exportOpen"
      :date-range="reportsStore.dateRange"
      @export="handleFullExport"
    />
  </section>
</template>

<style scoped>
.reports-split-grid {
  display: grid;
  gap: 1rem;
  grid-template-columns: minmax(0, 1fr);
}

@media (min-width: 1200px) {
  .reports-split-grid {
    grid-template-columns: minmax(0, 1.65fr) minmax(320px, 1fr);
  }
}
</style>
