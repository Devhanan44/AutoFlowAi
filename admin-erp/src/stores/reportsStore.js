import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'

export const DATE_RANGE_OPTIONS = [
  { id: '7d', label: 'Last 7 Days' },
  { id: '30d', label: 'Last 30 Days' },
  { id: '90d', label: 'Last 90 Days' },
  { id: '6m', label: 'Last 6 Months' },
  { id: 'ytd', label: 'Year to Date' },
]

export const REPORT_TABS = [
  { id: 'revenue-utilization', label: 'Booking Value & Utilization' },
  { id: 'b2b-vs-retail', label: 'B2B Corporate vs. Retail' },
  { id: 'roi-depreciation', label: 'Vehicle ROI & Depreciation' },
  { id: 'tolls-challans', label: 'Tolls & Challans' },
  { id: 'scheduled-tax', label: 'Saved Schedules & Reports' },
]

const KPI_STROKE_TOKENS = {
  'gross-revenue': 'var(--status-success)',
  'net-profit': 'var(--accent-primary)',
  'fleet-utilization': 'var(--accent-secondary)',
  'maintenance-tolls': 'var(--status-warning)',
}

export const useReportsStore = defineStore('reports', () => {
  const { request } = useApiFetch()
  const dateRange = ref('30d')
  const activeTab = ref('revenue-utilization')
  const overview = ref(null)
  const loading = ref(false)
  const syncing = ref(false)
  const error = ref('')
  const isLiveData = ref(false)
  const lastSyncedAt = ref(null)
  let latestOverviewRequest = 0

  const kpiCards = computed(() =>
    (overview.value?.kpis || []).map((item) => ({
      id: item.id,
      label: item.label,
      value: item.value,
      formattedValue: item.formatted_value,
      subtitle: item.subtitle,
      subtitleTone: item.subtitle_tone,
      sparkline: item.sparkline || [],
      strokeToken: KPI_STROKE_TOKENS[item.id] || 'var(--accent-primary)',
    })),
  )

  const monthlyRevenueExpense = computed(() =>
    (overview.value?.monthly_series || []).map((item) => ({
      period: item.period,
      periodStart: item.period_start,
      rentalIncome: item.rental_income,
      b2bLeases: item.b2b_leases,
      operatingExpenses: item.operating_expenses,
    })),
  )

  const segmentBreakdown = computed(() => {
    const raw = overview.value?.segment_breakdown
    if (!raw) {
      return { totalAmount: 0, totalLabel: 'PKR 0', segments: [] }
    }
    return {
      totalAmount: raw.total_amount,
      totalLabel: raw.total_label,
      segments: raw.segments || [],
    }
  })

  const vehicleYields = computed(() =>
    (overview.value?.vehicle_yields || []).map((item) => ({
      id: item.id,
      vehicle: item.vehicle,
      plate: item.plate,
      category: item.category,
      trips: item.trips,
      utilization: item.utilization,
      grossRevenue: item.gross_revenue,
      netProfit: item.net_profit,
      status: item.status,
      purchaseCost: item.purchase_cost,
      depreciationRate: item.depreciation_rate,
      annualRoi: item.annual_roi,
    })),
  )

  const complianceReports = computed(() => overview.value?.compliance_reports || [])

  const b2bContracts = computed(() =>
    (overview.value?.b2b_contracts || []).map((item) => ({
      id: item.id,
      client: item.client,
      ntnNumber: item.ntn_number,
      vehicles: item.vehicles,
      periodBilling: item.period_billing,
      utilization: item.utilization,
      contractStatus: item.contract_status,
    })),
  )

  const tollChallanLedger = computed(() => overview.value?.toll_challan_ledger || [])

  const scheduledReports = computed(() =>
    (overview.value?.scheduled_reports || []).map((item) => ({
      id: item.id,
      title: item.title,
      reportType: item.report_type,
      frequency: item.frequency,
      format: item.export_format,
      recipient: item.recipient_email,
      nextRun: item.next_run_date,
      active: item.active,
    })),
  )

  async function fetchOverview({ quiet = false } = {}) {
    const requestId = ++latestOverviewRequest
    if (quiet) syncing.value = true
    else loading.value = true
    error.value = ''
    try {
      const data = await request('/reports/overview', {
        query: { range: dateRange.value },
      })
      if (requestId !== latestOverviewRequest) return null
      overview.value = data
      isLiveData.value = true
      lastSyncedAt.value = data?.last_synced_at ? new Date(data.last_synced_at) : new Date()
      return data
    } catch (fetchError) {
      if (requestId !== latestOverviewRequest) return null
      overview.value = null
      isLiveData.value = false
      lastSyncedAt.value = null
      error.value =
        fetchError instanceof Error
          ? fetchError.message
          : 'Unable to load reports and analytics from backend.'
      return null
    } finally {
      if (requestId === latestOverviewRequest) {
        loading.value = false
        syncing.value = false
      }
    }
  }

  async function setDateRange(nextRange) {
    if (!DATE_RANGE_OPTIONS.some((option) => option.id === nextRange)) return
    dateRange.value = nextRange
    await fetchOverview({ quiet: Boolean(overview.value) })
  }

  function setActiveTab(nextTab) {
    if (REPORT_TABS.some((tab) => tab.id === nextTab)) {
      activeTab.value = nextTab
    }
  }

  async function syncReports() {
    return fetchOverview({ quiet: Boolean(overview.value) })
  }

  async function addScheduledReport(payload) {
    const created = await request('/reports/schedules', {
      method: 'POST',
      body: {
        title: payload.title,
        report_type: payload.reportType,
        frequency: payload.frequency,
        export_format: payload.format,
        recipient_email: payload.recipient,
        next_run_date: payload.nextRun,
      },
    })
    if (overview.value) {
      overview.value = {
        ...overview.value,
        scheduled_reports: [created, ...(overview.value.scheduled_reports || [])],
      }
    }
    return created
  }

  async function toggleScheduledReport(id) {
    const updated = await request(`/reports/schedules/${encodeURIComponent(id)}/toggle`, {
      method: 'PATCH',
    })
    if (overview.value) {
      overview.value = {
        ...overview.value,
        scheduled_reports: (overview.value.scheduled_reports || []).map((item) =>
          item.id === id ? updated : item,
        ),
      }
    }
    return updated
  }

  async function removeScheduledReport(id) {
    await request(`/reports/schedules/${encodeURIComponent(id)}`, {
      method: 'DELETE',
    })
    if (overview.value) {
      overview.value = {
        ...overview.value,
        scheduled_reports: (overview.value.scheduled_reports || []).filter(
          (item) => item.id !== id,
        ),
      }
    }
  }

  return {
    dateRange,
    activeTab,
    overview,
    loading,
    syncing,
    error,
    isLiveData,
    lastSyncedAt,
    kpiCards,
    monthlyRevenueExpense,
    segmentBreakdown,
    vehicleYields,
    complianceReports,
    b2bContracts,
    tollChallanLedger,
    scheduledReports,
    fetchOverview,
    setDateRange,
    setActiveTab,
    syncReports,
    addScheduledReport,
    toggleScheduledReport,
    removeScheduledReport,
  }
})
