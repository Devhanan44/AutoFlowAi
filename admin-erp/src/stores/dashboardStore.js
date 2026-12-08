import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'
import { sampleAlerts, sampleVehicles } from '@/components/dashboard/dashboardSamples'

const copy = {
  shell: {
    brand: 'AutoFlow AI',
    brandMonogram: 'A',
    brandSubtitle: 'Fleet Operations Platform',
    searchPlaceholder: 'Search vehicles, drivers, locations...',
    openNavigation: 'Open navigation',
    notifications: 'Notifications',
    profileInitials: 'OA',
    profileName: 'Operations Admin',
    profileRole: 'Fleet Manager',
    navigationLabel: 'Primary navigation',
    dashboardNavigationLabel: 'Dashboard',
    systemOnline: 'System online',
    allSystemsOperational: 'All systems operational',
  },
  title: 'Fleet Operations',
  live: 'Live Fleet Data',
  sample: 'Sample Fleet Data',
  preview: 'Previewing sample data',
  updated: 'Operational analytics',
  sync: 'Sync data',
  syncing: 'Syncing data',
  lastSynced: 'Last synced',
  errorsTitle: 'Some dashboard data could not be refreshed',
  kpis: [
    { key: 'fleet', label: 'Total fleet', description: 'Vehicles in fleet' },
    { key: 'active', label: 'Active vehicles', description: 'Currently operational' },
    { key: 'exceptions', label: 'Open exceptions', description: 'Items needing attention' },
    { key: 'delivery', label: 'On-time delivery', description: 'Last seven days' },
  ],
  utilization: {
    title: 'Vehicle Fleet Utilization',
    centerLabel: 'Active Fleet',
    trendLabel: 'Utilization trend · last 30 days',
  },
  compliance: {
    title: 'Active Vehicles & Compliance Status',
    activeLabel: 'Active Vehicles',
    passLabel: 'Compliance Pass',
    reportingLabel: 'Fleet Reporting',
  },
  delivery: {
    title: 'On-Time Delivery Performance',
    unit: 'on-time',
  },
  exceptions: {
    title: 'Critical Exceptions & Alerts',
    bannerTitle: 'High Priority Alerts',
    criticalLabel: 'Critical',
    warningLabel: 'Warning',
    empty: 'No open exceptions.',
    fallbackItems: [
      { id: 'idling', label: 'Excessive idling', count: 2, severity: 'warning' },
      { id: 'speeding', label: 'Speeding violation', count: 1, severity: 'critical' },
      { id: 'geofence', label: 'Geofence deviation', count: 1, severity: 'warning' },
    ],
  },
  driverSafety: {
    title: 'Driver Health & Safety Score',
    ratingLabel: 'Driver rating',
    indexLabel: 'Safety index',
    scoreMaximum: 5,
    safetyIndexMaximum: 100,
  },
  mileage: {
    title: 'Total Fleet Mileage & Fuel Efficiency',
    mileageLabel: 'Total monthly mileage',
    efficiencyLabel: 'Fleet fuel efficiency',
    zonesLabel: 'Operating zones',
    distanceUnit: 'km',
    fuelEfficiencyUnit: 'km/L',
  },
  bookings: {
    title: 'Active Booking Activity & Verification',
    subtitle: 'Live booking, settlement, and operational details',
    searchPlaceholder: 'Search bookings, customers, or status',
    currencyPrefix: 'PKR',
    empty: 'No active booking records available.',
    tabs: ['All', 'On Trip', 'Approved', 'Pending'],
    columns: [
      { key: 'booking_code', label: 'Booking ID', sortable: true },
      { key: 'customer', label: 'Customer', sortable: true },
      { key: 'kycStatus', label: 'AI OCR KYC' },
      { key: 'mtagChallan', label: 'M-Tag / Challan' },
      { key: 'totalAmount', label: 'Total Amount', sortable: true },
      { key: 'tripStatus', label: 'Trip Status' },
    ],
    unknown: '—',
    customerTypeFallback: 'Customer',
    totalsLabel: 'Showing',
    recordsLabel: 'bookings',
  },
}

const defaultUtilization = {
  total: 48,
  active: 41,
  segments: [
    { id: 'operational', label: 'Operational', value: 85, color: 'var(--af-accent-success)' },
    { id: 'idle', label: 'Idle', value: 10, color: 'var(--af-accent-warning)' },
    { id: 'maintenance', label: 'Maintenance', value: 5, color: 'var(--af-border-strong)' },
  ],
  trend: [34, 36, 32, 38, 35, 40, 42, 37, 39, 38, 41],
}

export const useDashboardStore = defineStore('dashboard', () => {
  const { request } = useApiFetch()
  const kpis = ref([
    { ...copy.kpis[0], value: '48' },
    { ...copy.kpis[1], value: '41' },
    { ...copy.kpis[2], value: '4' },
    { ...copy.kpis[3], value: '94%' },
  ])
  const utilization = ref({ ...defaultUtilization })
  const compliance = ref({
    activeCount: 46,
    fleetCount: 48,
    activePercent: 96,
    passPercent: 98,
    reportingPercent: 96,
  })
  const deliveryTrend = ref({
    title: copy.delivery.title,
    percentage: 94,
    delta: 'Up 4% over the last 7 days',
    points: [54, 45, 50, 75, 47, 70, 47, 52, 73, 56, 49, 40, 67, 69],
  })
  const exceptions = ref({
    criticalCount: 3,
    warningCount: 1,
    items: copy.exceptions.fallbackItems.map((item) => ({ ...item })),
  })
  const driverSafety = ref({
    score: 4.5,
    scoreMaximum: copy.driverSafety.scoreMaximum,
    safetyIndex: 95,
    safetyIndexMaximum: copy.driverSafety.safetyIndexMaximum,
    tiers: [
      { id: 'high', label: '90+', count: 35, percent: 91 },
      { id: 'mid', label: '80–89', count: 10, percent: 16 },
      { id: 'low', label: '<80', count: 1, percent: 2 },
    ],
  })
  const mileageEfficiency = ref({
    monthlyKm: 12500,
    efficiency: 4.8,
    zones: [
      { id: 'north', name: 'North district', vehicles: 18, mileageKm: 4820, utilization: 78, x: 65, y: 38 },
      { id: 'central', name: 'Central district', vehicles: 20, mileageKm: 5160, utilization: 84, x: 43, y: 82 },
      { id: 'south', name: 'South district', vehicles: 10, mileageKm: 2520, utilization: 62, x: 76, y: 124 },
    ],
  })
  const liveVehicles = ref(sampleVehicles.map((vehicle) => ({ ...vehicle })))
  const securityAlerts = ref(sampleAlerts.map((alert) => ({ ...alert })))
  const recentBookings = ref([
    { id: 'booking-1', booking_code: 'AF-2481', customer_name: 'Amina Khalid', customer_type: 'Corporate', kyc_status: 'approved', mtag_amount: 1850, challan_amount: 0, total_amount: 24800, status: 'On Trip' },
    { id: 'booking-2', booking_code: 'AF-2479', customer_name: 'Omar Farooq', customer_type: 'Individual', kyc_status: 'pending', mtag_amount: 920, challan_amount: 450, total_amount: 17600, status: 'Pending' },
    { id: 'booking-3', booking_code: 'AF-2475', customer_name: 'Nexa Logistics', customer_type: 'Corporate', kyc_status: 'approved', mtag_amount: 2100, challan_amount: 0, total_amount: 32100, status: 'Approved' },
  ])
  const content = ref(copy)
  const vehicleCount = ref(defaultUtilization.total)
  const errors = ref([])
  const loading = ref(false)
  const lastSynced = ref(null)
  const selectedExceptionId = ref(null)
  const gpsConnected = ref(false)
  const liveDataAvailable = ref(false)
  const navigationItems = ref([
    { label: 'Dashboard', route: 'dashboard', icon: 'grid' },
    { label: 'Fleet & Assets', route: 'fleet-assets', icon: 'fleet' },
    { label: 'Live Operations Map', route: 'dashboard', icon: 'map' },
    { label: 'Geofencing & Alerts', route: 'geofencing-alerts', icon: 'shield', roles: ['admin', 'staff'], permission: 'geofence:view', badgeKey: 'geofenceAlerts' },
    { label: 'Compliance & Safety', route: 'compliance-safety', icon: 'check' },
    { label: 'Staff', route: 'staff', icon: 'users', roles: ['admin', 'staff'], permission: 'staff:view', badgeKey: 'staffOnDuty' },
    { label: 'Workshop', route: 'workshop-inventory', icon: 'tool', roles: ['admin', 'staff'], permission: 'workshop:view', badgeKey: 'lowStock' },
    { label: 'Reports & Analytics', route: 'dashboard', icon: 'chart' },
    { label: 'Fuel & Efficiency', route: 'dashboard', icon: 'fuel' },
    { label: 'Maintenance', route: 'dashboard', icon: 'tool' },
    { label: 'Users & Access', route: 'dashboard', icon: 'users' },
    { label: 'Settings', route: 'dashboard', icon: 'settings' },
  ])
  const profile = ref({ name: null, role: null, initials: null })
  const searchQuery = ref('')

  const recentAlerts = computed(() => securityAlerts.value)
  const bookings = computed(() => recentBookings.value)
  const availableCount = computed(() =>
    liveVehicles.value.filter((vehicle) => String(vehicle.status).toLowerCase() === 'available').length,
  )
  const onTripCount = computed(() =>
    liveVehicles.value.filter((vehicle) =>
      /trip|moving|active|route|in_progress/i.test(String(vehicle.status)),
    ).length,
  )
  const kpiCards = computed(() => [
    { label: content.value.kpis[0].label, value: vehicleCount.value, description: content.value.kpis[0].description, icon: 'fleet', tone: 'blue' },
    { label: content.value.kpis[1].label, value: onTripCount.value, description: content.value.kpis[1].description, icon: 'active', tone: 'green' },
    { label: content.value.kpis[2].label, value: securityAlerts.value.length, description: content.value.kpis[2].description, icon: 'alert', tone: 'red' },
    { label: content.value.kpis[3].label, value: `${deliveryTrend.value.percentage}%`, description: deliveryTrend.value.delta, icon: 'delivery', tone: 'violet' },
  ])

  function setFleetMetrics(vehicles) {
    if (!vehicles.length) {
      vehicleCount.value = 0
      utilization.value = {
        ...utilization.value,
        total: 0,
        active: 0,
        segments: utilization.value.segments.map((segment) => ({ ...segment, value: 0 })),
      }
      compliance.value = { ...compliance.value, fleetCount: 0, activeCount: 0, activePercent: 0 }
      return
    }

    vehicleCount.value = vehicles.length
    const operational = vehicles.filter((vehicle) => /active|moving|trip|available|route/i.test(String(vehicle.status))).length
    const idle = vehicles.filter((vehicle) => /idle|parked/i.test(String(vehicle.status))).length
    const maintenance = vehicles.filter((vehicle) => /maintenance|service/i.test(String(vehicle.status))).length
    const knownTotal = operational + idle + maintenance
    const segmentValues = knownTotal
      ? [operational, idle, maintenance].map((count) => Math.round((count / knownTotal) * 100))
      : [0, 0, 0]
    utilization.value = {
      ...utilization.value,
      total: vehicles.length,
      active: operational,
      segments: utilization.value.segments.map((segment, index) => ({ ...segment, value: segmentValues[index] })),
    }
    compliance.value = {
      ...compliance.value,
      fleetCount: vehicles.length,
      activeCount: operational,
      activePercent: Math.round((operational / vehicles.length) * 100),
    }
  }

  async function fetchDashboardOverview() {
    loading.value = true
    errors.value = []
    try {
      const results = await Promise.allSettled([
        request('/vehicles/'),
        request('/bookings/'),
        request('/geofence/alerts?limit=20'),
        request('/geofence/telemetry'),
      ])
      const [vehicleResult, bookingResult, alertResult, telemetryResult] = results

      if (vehicleResult.status === 'fulfilled') {
        const vehicles = Array.isArray(vehicleResult.value) ? vehicleResult.value : []
        if (vehicles.length) {
          vehicleCount.value = vehicles.length
          liveVehicles.value = vehicles
          setFleetMetrics(vehicles)
          liveDataAvailable.value = true
        }
      } else {
        errors.value.push(`Fleet data: ${String(vehicleResult.reason?.message ?? vehicleResult.reason)}`)
      }
      if (bookingResult.status === 'fulfilled') {
        const fetchedBookings = Array.isArray(bookingResult.value) ? bookingResult.value : []
        if (fetchedBookings.length) {
          recentBookings.value = fetchedBookings
          liveDataAvailable.value = true
        }
      } else {
        errors.value.push(`Bookings: ${String(bookingResult.reason?.message ?? bookingResult.reason)}`)
      }
      if (alertResult.status === 'fulfilled') {
        const alerts = Array.isArray(alertResult.value) ? alertResult.value : []
        if (alerts.length) {
          securityAlerts.value = alerts
          const criticalCount = alerts.filter((alert) => /critical|high/i.test(String(alert.severity ?? alert.priority))).length
          const warningCount = alerts.filter((alert) => /warning|medium/i.test(String(alert.severity ?? alert.priority))).length
          exceptions.value = {
            ...exceptions.value,
            criticalCount,
            warningCount,
            items: alerts.slice(0, 5).map((alert, index) => ({
              id: alert.id ?? `alert-${index}`,
              label: alert.title ?? alert.message ?? alert.type ?? content.value.exceptions.title,
              count: 1,
              severity: alert.severity ?? alert.priority ?? 'warning',
            })),
          }
        }
      } else {
        errors.value.push(`Security alerts: ${String(alertResult.reason?.message ?? alertResult.reason)}`)
      }
      if (telemetryResult.status === 'fulfilled') {
        const telemetry = Array.isArray(telemetryResult.value) ? telemetryResult.value : []
        if (telemetry.length) {
          liveVehicles.value = telemetry
          liveDataAvailable.value = true
        }
        gpsConnected.value = true
      } else {
        gpsConnected.value = false
        errors.value.push(`Vehicle telemetry: ${String(telemetryResult.reason?.message ?? telemetryResult.reason)}`)
      }
      kpis.value = [
        { ...content.value.kpis[0], value: vehicleCount.value },
        { ...content.value.kpis[1], value: onTripCount.value },
        { ...content.value.kpis[2], value: securityAlerts.value.length },
        { ...content.value.kpis[3], value: `${deliveryTrend.value.percentage}%` },
      ]
      lastSynced.value = new Date()
    } finally {
      loading.value = false
    }
  }

  function syncDashboardData() {
    return fetchDashboardOverview()
  }

  async function toggleImmobilizer(vehicleId) {
    if (vehicleId === undefined || vehicleId === null || vehicleId === '') {
      throw new TypeError('A vehicle identifier is required to toggle the immobilizer.')
    }
    const result = await request(`/geofence/vehicles/${encodeURIComponent(vehicleId)}/immobilizer`, {
      method: 'POST',
      body: {},
    })
    const updatedState = result?.immobilized ?? result?.is_immobilized
    if (typeof updatedState === 'boolean') {
      liveVehicles.value = liveVehicles.value.map((vehicle) =>
        String(vehicle.id ?? vehicle.vehicle_id) === String(vehicleId)
          ? { ...vehicle, immobilized: updatedState, is_immobilized: updatedState }
          : vehicle,
      )
    }
    return result
  }

  function selectException(item) {
    selectedExceptionId.value = selectedExceptionId.value === item.id ? null : item.id
  }

  const fetchDashboard = fetchDashboardOverview
  const syncStats = syncDashboardData
  function dashboardBookings(nextBookings) {
    recentBookings.value = nextBookings
  }

  return {
    kpis,
    utilization,
    compliance,
    deliveryTrend,
    exceptions,
    driverSafety,
    mileageEfficiency,
    liveVehicles,
    securityAlerts,
    recentBookings,
    content,
    vehicleCount,
    availableCount,
    onTripCount,
    bookings,
    recentAlerts,
    errors,
    loading,
    lastSynced,
    selectedExceptionId,
    gpsConnected,
    liveDataAvailable,
    navigationItems,
    profile,
    searchQuery,
    kpiCards,
    fetchDashboardOverview,
    syncDashboardData,
    toggleImmobilizer,
    selectException,
    fetchDashboard,
    syncStats,
    dashboardBookings,
  }
})
