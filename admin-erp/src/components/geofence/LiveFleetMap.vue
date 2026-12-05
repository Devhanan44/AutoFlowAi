<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import L from 'leaflet'

const props = defineProps({
  vehicles: { type: Array, default: () => [] },
  zones: { type: Array, default: () => [] },
  embedded: { type: Boolean, default: false },
})

const mapElement = ref(null)
let map = null
let markers = []
let polygons = []

function cssVariable(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim()
}

function renderMarkers() {
  markers.forEach((marker) => marker.remove())
  markers = []
  if (!map) return
  for (const vehicle of props.vehicles) {
    const latitude = Number(vehicle.latitude ?? vehicle.lat)
    const longitude = Number(vehicle.longitude ?? vehicle.lng)
    if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) continue
    const status = String(vehicle.status).toLowerCase()
    const color = cssVariable(
      status.includes('breach') || status.includes('alert')
        ? '--accent-danger'
        : status.includes('moving') || status.includes('trip')
          ? '--accent-success'
          : '--accent-primary',
    )
    markers.push(
      L.circleMarker([latitude, longitude], { radius: 7, color, fillColor: color, fillOpacity: 0.9 })
        .bindPopup(vehicle.name || vehicle.plate_number || 'Vehicle')
        .addTo(map),
    )
  }
}

function renderZones() {
  polygons.forEach((polygon) => polygon.remove())
  polygons = []
  if (!map) return
  for (const zone of props.zones) {
    if (!Array.isArray(zone.coordinates) || zone.coordinates.length < 3) continue
    polygons.push(
      L.polygon(zone.coordinates, {
        color: cssVariable('--accent-success'),
        fillColor: cssVariable('--accent-success'),
        fillOpacity: 0.08,
        weight: 1,
        dashArray: '5 5',
      }).bindPopup(zone.name || 'Authorized zone').addTo(map),
    )
  }
}

function fitMapToContent() {
  if (!map) return
  const points = [
    ...props.vehicles.map((vehicle) => [
      Number(vehicle.latitude ?? vehicle.lat),
      Number(vehicle.longitude ?? vehicle.lng),
    ]),
    ...props.zones.flatMap((zone) => Array.isArray(zone.coordinates) ? zone.coordinates : []),
  ].filter(([latitude, longitude]) => Number.isFinite(latitude) && Number.isFinite(longitude))

  if (points.length) {
    map.fitBounds(L.latLngBounds(points), { padding: [32, 32], maxZoom: 12 })
  } else {
    map.setView([30.3753, 69.3451], 5)
  }
}

function refreshMap() {
  renderMarkers()
  renderZones()
  fitMapToContent()
}

onMounted(() => {
  map = L.map(mapElement.value).setView([31.5204, 74.3587], 10)
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap',
    maxZoom: 19,
  }).addTo(map)
  refreshMap()
})

watch(() => [props.vehicles, props.zones], refreshMap, { deep: true })

onBeforeUnmount(() => {
  map?.remove()
  map = null
})
</script>

<template>
  <section v-if="!embedded" class="overflow-hidden rounded-xl border border-af-border-subtle bg-white">
    <header class="flex min-h-16 items-center justify-between border-b border-af-border-subtle px-5">
      <div>
        <h2 class="text-base font-semibold">Live Fleet &amp; Geofence View</h2>
        <p class="mt-1 text-sm text-af-text-muted">Vehicle, geofence, and real-time location tracking</p>
      </div>
      <span class="flex items-center gap-2 text-sm font-medium text-emerald-700">
        <span class="h-2 w-2 rounded-full bg-af-accent-success"></span>Live tracking
      </span>
    </header>
    <div ref="mapElement" class="h-[320px] bg-af-bg-app" role="application" aria-label="Live fleet map"></div>
  </section>
  <div v-else ref="mapElement" class="h-[320px] bg-af-bg-app sm:h-[390px]" role="application" aria-label="Live fleet map"></div>
</template>
