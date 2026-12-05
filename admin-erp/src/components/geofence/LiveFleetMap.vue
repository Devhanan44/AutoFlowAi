<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import L from 'leaflet'

const props = defineProps({
  vehicles: { type: Array, default: () => [] },
  zones: { type: Array, default: () => [] },
})

const mapElement = ref(null)
let map = null
let markers = []
let polygons = []

function renderMarkers() {
  markers.forEach((marker) => marker.remove())
  markers = []
  for (const vehicle of props.vehicles) {
    const latitude = Number(vehicle.latitude ?? vehicle.lat)
    const longitude = Number(vehicle.longitude ?? vehicle.lng)
    if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) continue
    const color =
      getComputedStyle(document.documentElement).getPropertyValue(
        vehicle.alert ? '--accent-danger' : '--accent-primary',
      ).trim()
    markers.push(
      L.circleMarker([latitude, longitude], { radius: 8, color, fillColor: color, fillOpacity: 0.75 })
        .bindPopup(vehicle.name || `Vehicle ${vehicle.vehicle_id}`)
        .addTo(map),
    )
  }
}

function renderZones() {
  polygons.forEach((polygon) => polygon.remove())
  polygons = []
  for (const zone of props.zones) {
    if (!Array.isArray(zone.coordinates) || zone.coordinates.length < 3) continue
    polygons.push(
      L.polygon(zone.coordinates, {
        color: getComputedStyle(document.documentElement)
          .getPropertyValue('--accent-warning')
          .trim(),
      })
        .bindPopup(zone.name || 'Geo-fence zone')
        .addTo(map),
    )
  }
}

onMounted(() => {
  map = L.map(mapElement.value).setView([30.3753, 69.3451], 5)
  L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; OpenStreetMap contributors',
    maxZoom: 19,
  }).addTo(map)
  renderMarkers()
  renderZones()
})

watch(() => props.vehicles, renderMarkers, { deep: true })
watch(() => props.zones, renderZones, { deep: true })

onBeforeUnmount(() => {
  map?.remove()
  map = null
})
</script>

<template>
  <div ref="mapElement" class="map" role="application" aria-label="Live vehicle map"></div>
</template>

<style scoped>
.map {
  min-height: 26rem;
  height: min(62vh, 42rem);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  background: var(--bg-raised);
  isolation: isolate;
}
</style>
