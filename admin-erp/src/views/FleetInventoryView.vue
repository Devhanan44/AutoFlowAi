<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'
import AssetFiltersBar from '@/components/fleet/AssetFiltersBar.vue'
import FleetDataGrid from '@/components/fleet/FleetDataGrid.vue'
import FleetMapPanel from '@/components/fleet/FleetMapPanel.vue'
import FleetStatsRow from '@/components/fleet/FleetStatsRow.vue'
import VehicleAssetModal from '@/components/fleet/VehicleAssetModal.vue'
import { useDashboardStore } from '@/stores/dashboardStore'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useFleetStore } from '@/stores/fleetStore'

const fleet = useFleetStore()
const dashboard = useDashboardStore()
const { alerts, pushAlert, dismissAlert } = useDynamicAlert()
const modalOpen = ref(false)
const modalKind = ref('vehicle')
const modalMode = ref('create')
const modalRecord = ref(null)
const saving = ref(false)
const selectedId = ref(null)
const importInput = ref(null)

const allRecords = computed(() => {
  const vehicles = fleet.vehicles.map((vehicle) => {
    const status = vehicle.status === 'available'
      ? 'operational'
      : vehicle.status === 'on_trip'
        ? 'in_operation'
        : String(vehicle.status ?? 'inactive').toLowerCase()
    const vehicleId = String(vehicle.id ?? '')
    const numericId = vehicleId.match(/(\d+)$/)?.[1]
    return {
      mapId: `vehicle-${vehicle.id}`,
      kind: 'vehicle',
      label: vehicle.id == null ? vehicle.plate_number : `V${numericId ? numericId.padStart(3, '0') : vehicle.id}`,
      category: vehicle.category ?? 'Vehicle',
      makeModel: [vehicle.brand, vehicle.name, vehicle.model_year].filter(Boolean).join(' '),
      status,
      statusLabel: status.replaceAll('_', ' ').replace(/\b\w/g, (letter) => letter.toUpperCase()),
      location: vehicle.location ?? '',
      operator: vehicle.operator_name ?? '',
      lastServiceDate: vehicle.last_service_date ?? '',
      nextServiceDue: vehicle.next_service_due ?? '',
      dueSoon: isDue(vehicle.next_service_due),
      latitude: coordinate(vehicle.latitude),
      longitude: coordinate(vehicle.longitude),
      source: vehicle,
    }
  })
  const assets = fleet.assets.map((asset) => {
    const status = String(asset.status ?? 'inactive').toLowerCase().replaceAll(' ', '_')
    return {
      mapId: `asset-${asset.id}`,
      kind: 'asset',
      label: asset.asset_code ?? `A${String(asset.id).padStart(3, '0')}`,
      category: asset.category ?? 'Asset',
      makeModel: [asset.make, asset.model, asset.name].filter(Boolean).join(' '),
      status,
      statusLabel: status.replaceAll('_', ' ').replace(/\b\w/g, (letter) => letter.toUpperCase()),
      location: asset.location ?? '',
      operator: asset.assigned_to ?? '',
      lastServiceDate: asset.last_service_date ?? '',
      nextServiceDue: asset.next_service_due ?? '',
      dueSoon: isDue(asset.next_service_due),
      latitude: coordinate(asset.latitude),
      longitude: coordinate(asset.longitude),
      source: asset,
    }
  })
  return [...vehicles, ...assets]
})

const filteredRecords = computed(() => {
  const query = fleet.filters.search.trim().toLocaleLowerCase()
  return allRecords.value.filter((record) => {
    const matchesKind = fleet.filters.kind === 'all' || record.kind === fleet.filters.kind
    const matchesStatus = !fleet.filters.status || record.status === fleet.filters.status
    const matchesCategory = !fleet.filters.category || record.category === fleet.filters.category
    const searchable = [
      record.label,
      record.category,
      record.makeModel,
      record.statusLabel,
      record.location,
      record.operator,
    ].join(' ').toLocaleLowerCase()
    return matchesKind && matchesStatus && matchesCategory && (!query || searchable.includes(query))
  })
})

const categories = computed(() =>
  [...new Set(allRecords.value.map((record) => record.category).filter(Boolean))].sort(),
)
const stats = computed(() => [
  { key: 'vehicles', label: fleet.content.stats[0].label, value: fleet.vehicles.length },
  { key: 'assets', label: fleet.content.stats[1].label, value: fleet.assets.length },
  {
    key: 'vehiclesInOperation',
    label: fleet.content.stats[2].label,
    value: fleet.vehicles.filter((vehicle) => ['available', 'operational', 'on_trip', 'in_operation', 'moving', 'active'].includes(String(vehicle.status).toLowerCase())).length,
  },
  {
    key: 'assetsInField',
    label: fleet.content.stats[3].label,
    value: fleet.assets.filter((asset) => ['in_field', 'in use', 'in_use'].includes(String(asset.status).toLowerCase())).length,
  },
  {
    key: 'vehiclesDue',
    label: fleet.content.stats[4].label,
    value: fleet.vehicles.filter((vehicle) => isDue(vehicle.next_service_due)).length,
  },
  {
    key: 'assetsDue',
    label: fleet.content.stats[5].label,
    value: fleet.assets.filter((asset) => isDue(asset.next_service_due)).length,
  },
])

watch(
  () => dashboard.searchQuery,
  (search) => {
    if (fleet.filters.search !== search) fleet.filters = { ...fleet.filters, search }
  },
)
watch(
  () => fleet.filters.search,
  (search) => {
    if (dashboard.searchQuery !== search) dashboard.searchQuery = search
  },
)

onMounted(() => {
  void syncData()
})
onUnmounted(() => {
  dashboard.searchQuery = ''
  fleet.filters = { ...fleet.filters, search: '' }
})

function coordinate(value) {
  if (value === null || value === undefined || value === '') return Number.NaN
  const parsed = Number(value)
  return Number.isFinite(parsed) ? parsed : Number.NaN
}

function isDue(value) {
  if (!value) return false
  return String(value).slice(0, 10) <= new Date().toISOString().slice(0, 10)
}

async function syncData(showSuccess = false) {
  try {
    await fleet.syncFleetData()
    if (showSuccess) pushAlert('Fleet data synchronized.', 'success')
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
}

function openModal(kind, mode, record = null) {
  modalKind.value = kind
  modalMode.value = mode
  modalRecord.value = record
  modalOpen.value = true
}

function openCreate(kind) {
  openModal(kind, 'create')
}

async function saveRecord(payload) {
  saving.value = true
  try {
    const record = modalRecord.value?.source
    if (modalMode.value === 'create') {
      if (modalKind.value === 'vehicle') await fleet.createVehicle(payload)
      else await fleet.createAsset(payload)
    } else if (modalKind.value === 'vehicle') {
      await fleet.updateVehicle(record.id, payload)
    } else {
      await fleet.updateAsset(record.id, payload)
    }
    modalOpen.value = false
    pushAlert(modalMode.value === 'create' ? 'Record created.' : 'Record updated.', 'success')
  } catch (error) {
    pushAlert(error.message, 'danger')
  } finally {
    saving.value = false
  }
}

async function deleteRecord(record) {
  if (!window.confirm(fleet.content.errors.deleteConfirm)) return
  try {
    if (record.kind === 'vehicle') await fleet.deleteVehicle(record.source.id)
    else await fleet.deleteAsset(record.source.id)
    if (selectedId.value === record.mapId) selectedId.value = null
    pushAlert('Record deleted.', 'success')
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
}

function csvEscape(value) {
  const text = value === null || value === undefined ? '' : String(value)
  return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text
}

function exportData() {
  if (!filteredRecords.value.length) {
    pushAlert(fleet.content.errors.export, 'warning')
    return
  }
  const columns = [
    'record_type', 'asset_code', 'name', 'brand', 'model_year', 'plate_number', 'chassis_no',
    'category', 'seats', 'transmission', 'base_rate_per_day', 'current_mileage', 'status',
    'location', 'operator_name', 'assigned_to', 'last_service_date', 'next_service_due',
    'latitude', 'longitude', 'make', 'model',
  ]
  const lines = [
    columns.join(','),
    ...filteredRecords.value.map((record) => {
      const source = record.source
      return columns.map((column) =>
        csvEscape(column === 'record_type' ? record.kind : source[column]),
      ).join(',')
    }),
  ]
  const url = URL.createObjectURL(new Blob([lines.join('\r\n')], { type: 'text/csv;charset=utf-8' }))
  const link = document.createElement('a')
  link.href = url
  link.download = `autoflow-fleet-${new Date().toISOString().slice(0, 10)}.csv`
  link.click()
  URL.revokeObjectURL(url)
}

function parseCsv(text) {
  const rows = []
  let row = []
  let cell = ''
  let quoted = false
  for (let index = 0; index < text.length; index += 1) {
    const character = text[index]
    if (character === '"' && quoted && text[index + 1] === '"') {
      cell += '"'
      index += 1
    } else if (character === '"') {
      quoted = !quoted
    } else if (character === ',' && !quoted) {
      row.push(cell)
      cell = ''
    } else if ((character === '\n' || character === '\r') && !quoted) {
      if (character === '\r' && text[index + 1] === '\n') index += 1
      row.push(cell)
      if (row.some((value) => value !== '')) rows.push(row)
      row = []
      cell = ''
    } else {
      cell += character
    }
  }
  row.push(cell)
  if (row.some((value) => value !== '')) rows.push(row)
  if (quoted) throw new Error('The CSV file contains an unterminated quoted field.')
  return rows
}

async function importData(event) {
  const file = event.target.files?.[0]
  if (!file) return
  try {
    const rows = parseCsv(await file.text())
    if (rows.length < 2) throw new Error(fleet.content.errors.noImportRows)
    const headers = rows[0].map((header) => header.trim().toLowerCase())
    let imported = 0
    const failures = []
    for (const [index, values] of rows.slice(1).entries()) {
      const row = Object.fromEntries(headers.map((header, column) => [header, values[column] ?? '']))
      try {
        const recordType = row.record_type || (row.asset_code ? 'asset' : 'vehicle')
        if (recordType.toLowerCase() === 'asset') {
          await fleet.createAsset({
            asset_code: row.asset_code,
            name: row.name,
            category: row.category,
            make: row.make || null,
            model: row.model || null,
            status: row.status || 'operational',
            location: row.location || null,
            assigned_to: row.assigned_to || null,
            last_service_date: row.last_service_date || null,
            next_service_due: row.next_service_due || null,
            latitude: row.latitude ? Number(row.latitude) : null,
            longitude: row.longitude ? Number(row.longitude) : null,
          })
        } else {
          const vehicleStatus = row.status?.toLowerCase().replaceAll(' ', '_')
          await fleet.createVehicle({
            name: row.name,
            brand: row.brand,
            model_year: Number(row.model_year),
            plate_number: row.plate_number,
            chassis_no: row.chassis_no,
            category: row.category,
            seats: row.seats ? Number(row.seats) : 5,
            transmission: row.transmission || 'Automatic',
            base_rate_per_day: Number(row.base_rate_per_day),
            current_mileage: row.current_mileage ? Number(row.current_mileage) : 0,
            status: vehicleStatus === 'operational' ? 'available' : vehicleStatus === 'in_operation' ? 'on_trip' : (vehicleStatus || 'available'),
            location: row.location || null,
            operator_name: row.operator_name || null,
            last_service_date: row.last_service_date || null,
            next_service_due: row.next_service_due || null,
            latitude: row.latitude ? Number(row.latitude) : null,
            longitude: row.longitude ? Number(row.longitude) : null,
          })
        }
        imported += 1
      } catch (error) {
        failures.push(`${index + 2}: ${error.message}`)
        if (/401|403/.test(error.message)) break
      }
    }
    if (imported) {
      pushAlert(`${imported} ${fleet.content.errors.importSuccess}`, failures.length ? 'warning' : 'success')
      await syncData()
    }
    if (failures.length) pushAlert(`${fleet.content.errors.import} · ${failures.join('; ')}`, 'danger')
    if (!imported && !failures.length) throw new Error(fleet.content.errors.noImportRows)
  } catch (error) {
    pushAlert(`${fleet.content.errors.import}: ${error.message}`, 'danger')
  } finally {
    event.target.value = ''
  }
}
</script>

<template>
  <section class="space-y-4">
    <div v-if="alerts.length" class="fixed right-4 top-20 z-[80] flex w-[min(24rem,calc(100vw-2rem))] flex-col gap-2">
      <div
        v-for="alert in alerts"
        :key="alert.id"
        class="flex items-start justify-between gap-3 rounded-lg border px-4 py-3 text-sm shadow-lg"
        :class="alert.type === 'danger' ? 'border-af-accent-danger bg-af-accent-danger-soft text-af-accent-danger' : alert.type === 'success' ? 'border-af-accent-success bg-af-accent-success-soft text-af-accent-success' : 'border-af-accent-warning bg-af-accent-warning-soft text-af-text-primary'"
        role="status"
      >
        <span>{{ alert.message }}</span>
        <button type="button" class="shrink-0 font-semibold" aria-label="Dismiss notification" @click="dismissAlert(alert.id)">×</button>
      </div>
    </div>
    <header class="flex flex-col gap-3 xl:flex-row xl:items-center xl:justify-between">
      <div class="flex flex-wrap items-center gap-3">
        <h1 class="text-2xl font-bold tracking-tight text-af-text-primary">{{ fleet.content.title }}</h1>
        <span v-if="fleet.previewMode" class="rounded-full bg-af-accent-warning-soft px-2.5 py-1 text-[10px] font-medium text-af-accent-warning">
          {{ fleet.content.preview }}
        </span>
      </div>
      <div class="flex flex-wrap gap-2">
        <button type="button" class="inline-flex min-h-9 items-center gap-1.5 rounded-lg bg-af-accent-primary px-3 text-xs font-semibold text-af-text-inverse hover:opacity-90" @click="openCreate('vehicle')">
          <span aria-hidden="true">+</span>{{ fleet.content.actions.addVehicle }}
        </button>
        <button type="button" class="inline-flex min-h-9 items-center gap-1.5 rounded-lg bg-af-accent-primary px-3 text-xs font-semibold text-af-text-inverse hover:opacity-90" @click="openCreate('asset')">
          <span aria-hidden="true">+</span>{{ fleet.content.actions.addAsset }}
        </button>
        <button type="button" class="inline-flex min-h-9 items-center gap-1.5 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-xs font-semibold text-af-text-secondary hover:bg-af-bg-subtle" @click="exportData">
          <span aria-hidden="true">↓</span>{{ fleet.content.actions.export }}
        </button>
        <button type="button" class="inline-flex min-h-9 items-center gap-1.5 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-xs font-semibold text-af-text-secondary hover:bg-af-bg-subtle" @click="importInput?.click()">
          <span aria-hidden="true">↑</span>{{ fleet.content.actions.import }}
        </button>
        <button type="button" class="inline-flex min-h-9 items-center gap-1.5 rounded-lg bg-af-accent-primary px-3 text-xs font-semibold text-af-text-inverse hover:opacity-90 disabled:opacity-60" :disabled="fleet.loading" @click="syncData(true)">
          <span aria-hidden="true">{{ fleet.loading ? '◌' : '↻' }}</span>{{ fleet.loading ? fleet.content.actions.syncing : fleet.content.actions.sync }}
        </button>
        <input ref="importInput" type="file" accept=".csv,text/csv" class="hidden" @change="importData" />
      </div>
    </header>

    <FleetStatsRow :stats="stats" />

    <AssetFiltersBar
      v-model="fleet.filters"
      :statuses="fleet.content.statuses"
      :categories="categories"
      :labels="fleet.content.filters"
    />

    <p v-if="fleet.error" class="rounded-lg border border-af-accent-warning bg-af-accent-warning-soft px-4 py-2 text-sm text-af-text-primary" role="alert">
      {{ fleet.content.errors.load }}: {{ fleet.error }}
    </p>

    <div class="grid items-start gap-4 xl:grid-cols-[minmax(280px,0.75fr)_minmax(0,1.9fr)]">
      <FleetMapPanel
        :records="filteredRecords"
        :selected-id="selectedId"
        :labels="fleet.content.map"
        @select="selectedId = $event.mapId"
      />
      <FleetDataGrid
        :records="filteredRecords"
        :loading="fleet.loading"
        :labels="fleet.content.grid"
        :selected-id="selectedId"
        @select="selectedId = $event.mapId"
        @view="openModal($event.kind, 'view', $event)"
        @edit="openModal($event.kind, 'edit', $event)"
        @inspect="openModal($event.kind, 'inspect', $event)"
        @delete="deleteRecord"
      />
    </div>

    <VehicleAssetModal
      :open="modalOpen"
      :kind="modalKind"
      :mode="modalMode"
      :record="modalRecord"
      :saving="saving"
      @close="modalOpen = false"
      @submit="saveRecord"
    />
  </section>
</template>
