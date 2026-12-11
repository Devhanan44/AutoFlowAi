import { computed, ref, watch } from 'vue'

export const VEHICLE_STATUSES = ['Available', 'On Trip', 'Maintenance', 'Inactive']

export function useVehicleYieldFilter(vehiclesRef, pageSize = 5) {
  const searchQuery = ref('')
  const selectedCategory = ref('')
  const selectedStatus = ref('')
  const highYieldOnly = ref(false)
  const sortKey = ref('grossRevenue')
  const sortDirection = ref('desc')
  const page = ref(1)

  const categories = computed(() => {
    const set = new Set(
      (vehiclesRef.value || [])
        .map((row) => row.category)
        .filter((cat) => typeof cat === 'string' && cat.trim()),
    )
    return Array.from(set).sort((a, b) => a.localeCompare(b))
  })

  const filteredVehicles = computed(() => {
    const term = searchQuery.value.trim().toLowerCase()
    const list = (vehiclesRef.value || []).filter((row) => {
      const matchesSearch =
        !term ||
        `${row.vehicle} ${row.plate} ${row.category} ${row.status}`.toLowerCase().includes(term)
      const matchesCategory = !selectedCategory.value || row.category === selectedCategory.value
      const matchesStatus = !selectedStatus.value || row.status === selectedStatus.value
      const matchesHighYield = !highYieldOnly.value || row.utilization >= 85
      return matchesSearch && matchesCategory && matchesStatus && matchesHighYield
    })

    return [...list].sort((a, b) => {
      const factor = sortDirection.value === 'asc' ? 1 : -1
      const valA = a[sortKey.value]
      const valB = b[sortKey.value]
      if (typeof valA === 'number' && typeof valB === 'number') {
        return (valA - valB) * factor
      }
      return String(valA).localeCompare(String(valB)) * factor
    })
  })

  const pageCount = computed(() => Math.max(1, Math.ceil(filteredVehicles.value.length / pageSize)))

  const paginatedVehicles = computed(() => {
    const start = (page.value - 1) * pageSize
    return filteredVehicles.value.slice(start, start + pageSize)
  })

  watch([searchQuery, selectedCategory, selectedStatus, highYieldOnly], () => {
    page.value = 1
  })

  watch(pageCount, (count) => {
    if (page.value > count) page.value = count
  })

  function toggleSort(key) {
    if (sortKey.value === key) {
      sortDirection.value = sortDirection.value === 'asc' ? 'desc' : 'asc'
    } else {
      sortKey.value = key
      sortDirection.value = 'desc'
    }
  }

  function resetFilters() {
    searchQuery.value = ''
    selectedCategory.value = ''
    selectedStatus.value = ''
    highYieldOnly.value = false
    page.value = 1
  }

  return {
    searchQuery,
    selectedCategory,
    selectedStatus,
    highYieldOnly,
    categories,
    sortKey,
    sortDirection,
    page,
    pageSize,
    filteredVehicles,
    paginatedVehicles,
    pageCount,
    toggleSort,
    resetFilters,
  }
}
