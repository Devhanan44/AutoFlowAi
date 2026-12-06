<script setup>
import { computed, onMounted } from 'vue'
import ActiveBookingsTable from '@/components/dashboard/ActiveBookingsTable.vue'
import ComplianceStatusCard from '@/components/dashboard/ComplianceStatusCard.vue'
import DriverSafetyCard from '@/components/dashboard/DriverSafetyCard.vue'
import ExceptionsAlertCard from '@/components/dashboard/ExceptionsAlertCard.vue'
import FleetUtilizationCard from '@/components/dashboard/FleetUtilizationCard.vue'
import MileageZoneCard from '@/components/dashboard/MileageZoneCard.vue'
import TrendMetricCard from '@/components/dashboard/TrendMetricCard.vue'
import { useDashboardStore } from '@/stores/dashboardStore'

const dashboard = useDashboardStore()
const copy = computed(() => dashboard.content)
const syncStatus = computed(() =>
  dashboard.liveDataAvailable && dashboard.lastSynced
    ? `${copy.value.lastSynced} · ${dashboard.lastSynced.toLocaleTimeString()}`
    : copy.value.preview,
)

onMounted(() => dashboard.fetchDashboardOverview())
</script>

<template>
  <div class="space-y-4">
    <header class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <div class="flex flex-wrap items-center gap-3">
          <h1 class="text-2xl font-bold tracking-tight text-af-text-primary sm:text-3xl">{{ copy.title }}</h1>
          <span
            class="inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-medium"
            :class="dashboard.liveDataAvailable ? 'bg-af-accent-success-soft text-af-accent-success' : 'bg-af-accent-warning-soft text-af-accent-warning'"
          >
            <span class="h-2 w-2 rounded-full bg-current"></span>
            {{ copy.live }}
          </span>
        </div>
      </div>
      <div class="flex flex-wrap items-center justify-end gap-3">
        <span class="hidden text-sm text-af-text-muted sm:inline">{{ syncStatus }}</span>
        <button
          type="button"
          class="inline-flex min-h-10 items-center justify-center gap-2 rounded-lg bg-af-accent-primary px-4 text-sm font-semibold text-af-text-inverse transition hover:opacity-90 disabled:cursor-wait disabled:opacity-70"
          :disabled="dashboard.loading"
          @click="dashboard.syncDashboardData"
        >
          <span aria-hidden="true">{{ dashboard.loading ? '◌' : '↻' }}</span>
          {{ dashboard.loading ? copy.syncing : copy.sync }}
        </button>
      </div>
    </header>

    <section class="grid items-start gap-5 lg:grid-cols-3">
      <FleetUtilizationCard :model="dashboard.utilization" :copy="copy.utilization" />
      <ComplianceStatusCard :model="dashboard.compliance" :copy="copy.compliance" />
      <TrendMetricCard :model="dashboard.deliveryTrend" />
      <ExceptionsAlertCard
        :model="dashboard.exceptions"
        :copy="copy.exceptions"
        :selected-id="dashboard.selectedExceptionId"
        @select="dashboard.selectException"
      />
      <DriverSafetyCard :model="dashboard.driverSafety" :copy="copy.driverSafety" />
      <MileageZoneCard :model="dashboard.mileageEfficiency" :copy="copy.mileage" />
    </section>

    <section
      v-if="dashboard.errors.length"
      class="rounded-lg border border-af-accent-warning bg-af-accent-warning-soft px-4 py-3"
      role="status"
    >
      <h2 class="text-sm font-semibold text-af-text-primary">{{ copy.errorsTitle }}</h2>
      <ul class="mt-1 list-inside list-disc text-xs text-af-text-secondary">
        <li v-for="(error, index) in dashboard.errors" :key="index">{{ error }}</li>
      </ul>
    </section>

    <ActiveBookingsTable />
  </div>
</template>
