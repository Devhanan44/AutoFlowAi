<script setup>
import { onBeforeUnmount, onMounted, watch } from 'vue'
import L from 'leaflet'

const props = defineProps({
  records: { type: Array, required: true },
  selectedId: { type: [String, Number], default: null },
  labels: { type: Object, required: true },
})
const emit = defineEmits(['select'])

let map
let markers = []

function addLocalBaseMap() {
  const styles = getComputedStyle(document.documentElement)
  const baseColor = styles.getPropertyValue('--af-bg-subtle').trim()
  const roadColor = styles.getPropertyValue('--af-bg-surface').trim()
  const minorRoadColor = styles.getPropertyValue('--af-border-subtle').trim()
  const routeColor = styles.getPropertyValue('--af-accent-primary-soft').trim()
  const LocalTileLayer = L.GridLayer.extend({
    createTile() {
      const tile = document.createElement('canvas')
      const size = this.getTileSize()
      tile.width = size.x
      tile.height = size.y
      const context = tile.getContext('2d')
      context.fillStyle = baseColor
      context.fillRect(0, 0, size.x, size.y)
      context.strokeStyle = minorRoadColor
      context.lineWidth = 1
      for (let offset = 0; offset <= size.x; offset += 48) {
        context.beginPath()
        context.moveTo(offset, 0)
        context.lineTo(offset, size.y)
        context.stroke()
        context.beginPath()
        context.moveTo(0, offset)
        context.lineTo(size.x, offset)
        context.stroke()
      }
      context.strokeStyle = roadColor
      context.lineWidth = 7
      context.beginPath()
      context.moveTo(-20, size.y * 0.75)
      context.lineTo(size.x * 0.3, size.y * 0.52)
      context.lineTo(size.x * 0.68, size.y * 0.57)
      context.lineTo(size.x + 20, size.y * 0.28)
      context.stroke()
      context.strokeStyle = routeColor
      context.lineWidth = 3
      context.beginPath()
      context.moveTo(size.x * 0.18, -10)
      context.lineTo(size.x * 0.42, size.y * 0.35)
      context.lineTo(size.x * 0.36, size.y * 0.72)
      context.lineTo(size.x * 0.8, size.y + 10)
      context.stroke()
      return tile
    },
  })
  new LocalTileLayer({ tileSize: 256 }).addTo(map)
}

function colorFor(record) {
  const status = String(record.status).toLowerCase()
  const token = /maintenance|service|inspection/.test(status)
    ? '--af-status-maintenance'
    : /inactive|retired|offline/.test(status)
      ? '--af-status-inactive'
      : /alert|critical|breach/.test(status)
        ? '--af-accent-danger'
        : '--af-status-operational'
  return getComputedStyle(document.documentElement).getPropertyValue(token).trim()
}

function popupContent(record) {
  const root = document.createElement('div')
  const fields = [
    [props.labels.id, record.label],
    [props.labels.status, record.statusLabel],
    [props.labels.location, record.location || props.labels.locationUnavailable],
    [props.labels.coordinates, `${record.latitude.toFixed(5)}, ${record.longitude.toFixed(5)}`],
  ]
  for (const [label, value] of fields) {
    const line = document.createElement('div')
    const heading = document.createElement('strong')
    heading.textContent = `${label}: `
    line.append(heading, document.createTextNode(String(value)))
    root.append(line)
  }
  return root
}

function clearMarkers() {
  for (const marker of markers) marker.remove()
  markers = []
}

function renderMarkers() {
  if (!map) return
  clearMarkers()
  for (const record of props.records) {
    const latitude = Number(record.latitude)
    const longitude = Number(record.longitude)
    if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) continue
    const color = colorFor(record)
    const marker = L.circleMarker([latitude, longitude], {
      radius: String(record.mapId) === String(props.selectedId) ? 9 : 7,
      color: String(record.mapId) === String(props.selectedId)
        ? getComputedStyle(document.documentElement).getPropertyValue('--af-accent-primary').trim()
        : color,
      fillColor: color,
      fillOpacity: 0.9,
      weight: 2,
    })
      .bindPopup(popupContent(record))
      .on('click', () => emit('select', record))
      .addTo(map)
    markers.push(marker)
  }
  const points = markers.map((marker) => marker.getLatLng())
  if (points.length) map.fitBounds(L.latLngBounds(points), { padding: [28, 28], maxZoom: 13 })
  else map.setView([30.3753, 69.3451], 5)
}

onMounted(() => {
  map = L.map('fleet-assets-map', { scrollWheelZoom: false }).setView([30.3753, 69.3451], 5)
  addLocalBaseMap()
  renderMarkers()
  window.setTimeout(() => map?.invalidateSize(), 0)
})

watch(() => [props.records, props.selectedId], renderMarkers, { deep: true })

onBeforeUnmount(() => {
  clearMarkers()
  map?.remove()
  map = undefined
})
</script>

<template>
  <section class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <header class="flex flex-wrap items-center justify-between gap-3 border-b border-af-border-subtle px-4 py-3">
      <h2 class="text-sm font-semibold text-af-text-primary">{{ labels.title }}</h2>
      <div class="flex flex-wrap items-center gap-x-3 gap-y-1">
        <span v-for="legend in labels.legend" :key="legend.value" class="inline-flex items-center gap-1.5 text-[10px] text-af-text-secondary">
          <span class="h-2.5 w-2.5 rounded-full" :class="legend.className"></span>
          {{ legend.label }}
        </span>
      </div>
    </header>
    <div id="fleet-assets-map" class="h-[400px] bg-af-bg-subtle" role="application" :aria-label="labels.title"></div>
    <div v-if="!records.some((record) => Number.isFinite(Number(record.latitude)) && Number.isFinite(Number(record.longitude)))" class="border-t border-af-border-subtle px-4 py-2 text-xs text-af-text-muted">
      {{ labels.noCoordinates }}
    </div>
  </section>
</template>
