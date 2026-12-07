<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import L from 'leaflet'

const props = defineProps({
  vehicles: { type: Array, default: () => [] },
  zones: { type: Array, default: () => [] },
  embedded: { type: Boolean, default: false },
})

const mapElement = ref(null)
const search = ref('')
const filtersOpen = ref(false)
const showVehicles = ref(true)
const showZones = ref(true)
let map = null
let markers = []
let polygons = []
let hasFittedData = false

const visibleVehicles = computed(() => {
  const query = search.value.trim().toLowerCase()
  return props.vehicles.filter((vehicle) => showVehicles.value && (
    !query || [vehicle.name, vehicle.plate_number, vehicle.location].some((value) =>
      String(value || '').toLowerCase().includes(query),
    )
  ))
})
const visibleZones = computed(() => {
  const query = search.value.trim().toLowerCase()
  return props.zones.filter((zone) => showZones.value && zone.active !== false && (
    !query || String(zone.name || '').toLowerCase().includes(query)
  ))
})

function cssVariable(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim()
}

function renderMarkers() {
  markers.forEach((marker) => marker.remove())
  markers = []
  if (!map) return
  for (const vehicle of visibleVehicles.value) {
    const latitude = Number(vehicle.latitude ?? vehicle.lat)
    const longitude = Number(vehicle.longitude ?? vehicle.lng)
    if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) continue
    const status = String(vehicle.status || '').toLowerCase()
    const color = cssVariable(
      /breach|alert|critical/.test(status)
        ? '--status-critical'
        : /moving|trip|active|available/.test(status)
          ? '--status-active'
          : '--accent-primary',
    )
    markers.push(
      L.circleMarker([latitude, longitude], { radius: 7, color, fillColor: color, fillOpacity: 0.9 })
        .bindPopup(`${vehicle.name || vehicle.plate_number || 'Vehicle'}${vehicle.status ? ` · ${vehicle.status}` : ''}`)
        .addTo(map),
    )
  }
}

function renderZones() {
  polygons.forEach((polygon) => polygon.remove())
  polygons = []
  if (!map) return
  for (const zone of visibleZones.value) {
    if (!Array.isArray(zone.coordinates) || zone.coordinates.length < 3) continue
    const color = cssVariable('--status-active')
    const shape = /linear|route/i.test(String(zone.zone_type))
      ? L.polyline(zone.coordinates, { color, weight: 4, opacity: 0.9 })
      : L.polygon(zone.coordinates, {
        color,
        fillColor: color,
        fillOpacity: 0.13,
        weight: 2,
      })
    polygons.push(shape.bindPopup(zone.name || 'Geofence').addTo(map))
  }
}

function fitMapToContent() {
  if (!map) return
  const points = [
    ...visibleVehicles.value.map((vehicle) => [
      Number(vehicle.latitude ?? vehicle.lat),
      Number(vehicle.longitude ?? vehicle.lng),
    ]),
    ...visibleZones.value.flatMap((zone) => Array.isArray(zone.coordinates) ? zone.coordinates : []),
  ].filter(([latitude, longitude]) => Number.isFinite(latitude) && Number.isFinite(longitude))

  if (points.length) map.fitBounds(L.latLngBounds(points), { padding: [32, 32], maxZoom: 13 })
  else map.setView([31.5204, 74.3587], 11)
}

function refreshMap() {
  renderMarkers()
  renderZones()
  if (!hasFittedData && (visibleVehicles.value.length || visibleZones.value.length)) {
    fitMapToContent()
    hasFittedData = true
  }
}

onMounted(() => {
  map = L.map(mapElement.value, { zoomControl: false }).setView([31.5204, 74.3587], 11)
  L.control.zoom({ position: 'bottomleft' }).addTo(map)
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap',
    maxZoom: 19,
  }).addTo(map)
  refreshMap()
})

watch(() => [props.vehicles, props.zones, visibleVehicles.value, visibleZones.value], refreshMap, { deep: true })

onBeforeUnmount(() => {
  map?.remove()
  map = null
})
</script>

<template>
  <section class="overflow-hidden" :class="embedded ? '' : 'rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm'">
    <header v-if="!embedded" class="flex min-h-[58px] items-center justify-between gap-3 border-b border-af-border-subtle px-4 sm:px-5">
      <h2 class="text-base font-semibold text-af-text-primary">Geofence Map View</h2>
      <div class="flex items-center gap-2">
        <button
          type="button"
          class="rounded-lg border border-af-border-subtle px-3 py-1.5 text-xs font-medium text-af-text-primary hover:bg-af-bg-subtle"
          :aria-expanded="filtersOpen"
          @click="filtersOpen = !filtersOpen"
        >Filters</button>
        <span class="hidden items-center gap-2 text-xs font-medium text-af-accent-success sm:flex">
          <span class="h-2 w-2 rounded-full bg-af-accent-success"></span>Live fleet data
        </span>
      </div>
    </header>
    <div class="relative">
      <div ref="mapElement" class="bg-af-bg-subtle" :class="embedded ? 'h-[320px]' : 'h-[320px] sm:h-[390px]'" role="application" aria-label="Interactive geofence and fleet map"></div>
      <div class="absolute left-3 right-3 top-3 z-[500] flex justify-end gap-2 pointer-events-none">
        <label class="pointer-events-auto flex h-10 w-full max-w-[230px] items-center gap-2 rounded-lg border border-af-border-subtle bg-af-bg-card/95 px-3 shadow-sm">
          <span class="text-af-text-muted" aria-hidden="true">⌕</span>
          <input v-model="search" class="min-w-0 flex-1 bg-transparent text-xs text-af-text-primary outline-none placeholder:text-af-text-muted" placeholder="Search zones or vehicles" aria-label="Search zones or vehicles on map" />
          <button v-if="search" type="button" class="text-af-text-muted" aria-label="Clear map search" @click="search = ''">×</button>
        </label>
      </div>
      <div v-if="filtersOpen" class="absolute right-3 top-14 z-[500] grid min-w-40 gap-2 rounded-lg border border-af-border-subtle bg-af-bg-card p-3 text-xs shadow-lg">
        <label class="flex items-center gap-2"><input v-model="showZones" type="checkbox" class="accent-af-accent-primary" />Geofence boundaries</label>
        <label class="flex items-center gap-2"><input v-model="showVehicles" type="checkbox" class="accent-af-accent-primary" />Vehicle markers</label>
      </div>
      <div class="absolute bottom-3 right-3 z-[500] rounded-lg border border-af-border-subtle bg-af-bg-card/95 p-3 text-[11px] shadow-md">
        <strong class="mb-2 block text-af-text-primary">Map legend</strong>
        <span class="mb-1 flex items-center gap-2"><i class="h-2.5 w-2.5 rounded-sm bg-af-accent-success"></i>Active geofence</span>
        <span class="mb-1 flex items-center gap-2"><i class="h-2.5 w-2.5 rounded-full bg-af-accent-primary"></i>Vehicle inside</span>
        <span class="flex items-center gap-2"><i class="h-2.5 w-2.5 rounded-full bg-af-accent-danger"></i>Alert / breach</span>
      </div>
      <p v-if="!visibleZones.length && !visibleVehicles.length" class="absolute bottom-3 left-12 z-[400] rounded-md bg-af-bg-card/90 px-3 py-2 text-xs text-af-text-secondary">
        No geofences or located vehicles match this view.
      </p>
    </div>
  </section>
</template>
