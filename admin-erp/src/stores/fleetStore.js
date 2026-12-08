import { ref } from 'vue'
import { defineStore } from 'pinia'
import { useApiFetch } from '@/composables/useApiFetch'
import { createSampleAssets, createSampleVehicles } from '@/stores/fleetSamples'

export const useFleetStore = defineStore('fleet', () => {
  const content = ref({
    title: 'Fleet & Assets Overview',
    preview: 'Previewing sample data',
    actions: {
      addVehicle: 'Add New Vehicle',
      addAsset: 'Add New Asset',
      export: 'Export Data',
      import: 'Import Data',
      sync: 'Sync data',
      syncing: 'Syncing data',
    },
    stats: [
      { key: 'vehicles', label: 'Total Vehicles' },
      { key: 'assets', label: 'Total Assets' },
      { key: 'vehiclesInOperation', label: 'Vehicles in Operation' },
      { key: 'assetsInField', label: 'Assets in Field' },
      { key: 'vehiclesDue', label: 'Vehicles Due for Maintenance' },
      { key: 'assetsDue', label: 'Assets Due for Inspection' },
    ],
    filters: {
      search: 'Search ID, make, model, location, operator',
      searchId: 'fleet-asset-search',
      kind: 'Record type',
      allTypes: 'All types',
      vehicles: 'Vehicles',
      assets: 'Assets',
      status: 'Filter by status',
      allStatuses: 'All statuses',
      category: 'Filter by type',
      allCategories: 'All types',
    },
    statuses: [
      { value: 'operational', label: 'Operational' },
      { value: 'in_operation', label: 'In operation' },
      { value: 'in_field', label: 'In field' },
      { value: 'maintenance', label: 'Maintenance' },
      { value: 'inactive', label: 'Inactive' },
    ],
    map: {
      title: 'Map View',
      id: 'ID',
      status: 'Status',
      location: 'Location',
      coordinates: 'Coordinates',
      locationUnavailable: 'Location not reported',
      noCoordinates: 'No location coordinates are available for the current results.',
      legend: [
        { value: 'operational', label: 'Operational', className: 'bg-af-status-operational' },
        { value: 'maintenance', label: 'Maintenance', className: 'bg-af-status-maintenance' },
        { value: 'inactive', label: 'Inactive', className: 'bg-af-status-inactive' },
      ],
    },
    grid: {
      title: 'Data Grid',
      records: 'records',
      actions: 'Actions',
      columns: [
        { key: 'id', label: 'Asset/Vehicle ID' },
        { key: 'category', label: 'Type' },
        { key: 'makeModel', label: 'Make/Model' },
        { key: 'status', label: 'Current Status' },
        { key: 'location', label: 'Location' },
        { key: 'operator', label: 'Operator/Assigned To' },
        { key: 'lastServiceDate', label: 'Last Service Date' },
        { key: 'nextServiceDue', label: 'Next Service Due' },
      ],
      view: 'View details',
      edit: 'Edit record',
      inspect: 'Schedule service or inspection',
      delete: 'Delete record',
      loading: 'Loading fleet data…',
      empty: 'No fleet or asset records match these filters.',
      unavailable: '—',
      showing: 'Showing',
      of: 'of',
      previous: 'Previous page',
      next: 'Next page',
      page: 'Page',
    },
    errors: {
      sync: 'Could not load fleet data',
      load: 'Fleet data could not be loaded',
      save: 'Record could not be saved',
      delete: 'Record could not be deleted',
      import: 'Import could not be completed',
      export: 'No records are available to export.',
      deleteConfirm: 'Delete this record? This action cannot be undone.',
      importSuccess: 'records imported successfully.',
      noImportRows: 'The selected file contains no data rows.',
    },
  })
  const vehicles = ref(createSampleVehicles())
  const assets = ref(createSampleAssets())
  const filters = ref({ search: '', status: '', category: '', kind: 'all' })
  const loading = ref(false)
  const error = ref('')
  const errors = ref([])
  const previewMode = ref(true)
  const { request } = useApiFetch()

  async function fetchVehicles() {
    loading.value = true
    error.value = ''
    try {
      const result = await request('/vehicles/fleet')
      vehicles.value = Array.isArray(result) ? result : []
      return vehicles.value
    } catch (requestError) {
      error.value = requestError.message
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function fetchAssets() {
    loading.value = true
    error.value = ''
    try {
      const result = await request('/assets/')
      assets.value = Array.isArray(result) ? result : []
      return assets.value
    } catch (requestError) {
      error.value = requestError.message
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function syncFleetData() {
    loading.value = true
    error.value = ''
    errors.value = []
    try {
      const results = await Promise.allSettled([
        request('/vehicles/fleet'),
        request('/assets/'),
      ])
      const [vehicleResult, assetResult] = results
      if (vehicleResult.status === 'fulfilled') {
        vehicles.value = Array.isArray(vehicleResult.value) ? vehicleResult.value : []
      } else {
        errors.value.push(`Vehicles: ${String(vehicleResult.reason?.message ?? vehicleResult.reason)}`)
      }
      if (assetResult.status === 'fulfilled') {
        assets.value = Array.isArray(assetResult.value) ? assetResult.value : []
      } else {
        errors.value.push(`Assets: ${String(assetResult.reason?.message ?? assetResult.reason)}`)
      }
      if (errors.value.length) {
        previewMode.value = true
        error.value = errors.value.join(' · ')
        throw new Error(error.value)
      }
      previewMode.value = false
      return { vehicles: vehicles.value, assets: assets.value }
    } finally {
      loading.value = false
    }
  }

  async function createVehicle(payload) {
    const created = await request('/vehicles/', { method: 'POST', body: payload })
    vehicles.value = [...vehicles.value, created]
    return created
  }

  async function updateVehicle(id, payload) {
    const updated = await request(`/vehicles/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: payload,
    })
    vehicles.value = vehicles.value.map((vehicle) =>
      String(vehicle.id) === String(id) ? updated : vehicle,
    )
    return updated
  }

  async function deleteVehicle(id) {
    const previous = vehicles.value
    vehicles.value = previous.filter((vehicle) => String(vehicle.id) !== String(id))
    try {
      await request(`/vehicles/${encodeURIComponent(id)}`, { method: 'DELETE' })
    } catch (requestError) {
      vehicles.value = previous
      throw requestError
    }
  }

  async function createAsset(payload) {
    const created = await request('/assets/', { method: 'POST', body: payload })
    assets.value = [...assets.value, created]
    return created
  }

  async function updateAsset(id, payload) {
    const updated = await request(`/assets/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: payload,
    })
    assets.value = assets.value.map((asset) =>
      String(asset.id) === String(id) ? updated : asset,
    )
    return updated
  }

  async function deleteAsset(id) {
    const previous = assets.value
    assets.value = previous.filter((asset) => String(asset.id) !== String(id))
    try {
      await request(`/assets/${encodeURIComponent(id)}`, { method: 'DELETE' })
    } catch (requestError) {
      assets.value = previous
      throw requestError
    }
  }

  return {
    vehicles,
    assets,
    content,
    filters,
    loading,
    error,
    errors,
    previewMode,
    fetchVehicles,
    fetchAssets,
    syncFleetData,
    createVehicle,
    updateVehicle,
    deleteVehicle,
    createAsset,
    updateAsset,
    deleteAsset,
  }
})
