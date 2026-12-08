<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import L from 'leaflet'
import VehicleMarkerPopup from '@/components/operations-map/VehicleMarkerPopup.vue'

const props = defineProps({
  vehicles: { type: Array, default: () => [] },
  zones: { type: Array, default: () => [] },
  selectedVehicle: { type: Object, default: null },
  trackedVehicleId: { type: [Number, String], default: null },
  activeLayer: { type: String, default: 'dark' },
})
const emit = defineEmits(['select-vehicle'])

const mapElement = ref(null)
let map = null
let baseLayer = null
let labelLayer = null
let trafficLayer = null
let markerLayers = []
let zoneLayers = []
let fittedInitialBounds = false
let lastBaseLayer = 'dark'

const trafficTileUrl = import.meta.env.VITE_TRAFFIC_TILE_URL || ''
const trafficAttribution = import.meta.env.VITE_TRAFFIC_TILE_ATTRIBUTION || 'Traffic provider'
const layerDefinitions = {
  dark: {
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}',
    attribution: 'Tiles &copy; Esri',
    maxZoom: 16,
    labels: 'https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Reference/MapServer/tile/{z}/{y}/{x}',
  },
  satellite: {
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    attribution: 'Tiles &copy; Esri',
    maxZoom: 19,
  },
  terrain: {
    url: 'https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}',
    attribution: 'Tiles &copy; Esri',
    maxZoom: 19,
  },
}

function cssVariable(name) {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim()
}

function hasCoordinates(vehicle) {
  return vehicle.latitude !== undefined && vehicle.latitude !== null && vehicle.latitude !== ''
    && vehicle.longitude !== undefined && vehicle.longitude !== null && vehicle.longitude !== ''
    && Number.isFinite(Number(vehicle.latitude)) && Number.isFinite(Number(vehicle.longitude))
}

function statusColor(vehicle) {
  if (vehicle.hasAlert) return cssVariable('--status-alert')
  const status = String(vehicle.status || '').toLowerCase()
  if (/maintenance|service/.test(status)) return cssVariable('--status-idle')
  if (/moving|trip|active|route/.test(status)) return cssVariable('--status-moving')
  return cssVariable('--status-idle')
}

function renderBaseLayer() {
  if (!map) return
  if (props.activeLayer !== 'traffic' && layerDefinitions[props.activeLayer]) {
    lastBaseLayer = props.activeLayer
  }
  const definition = layerDefinitions[lastBaseLayer] || layerDefinitions.dark
  baseLayer?.remove()
  labelLayer?.remove()
  labelLayer = null
  baseLayer = L.tileLayer(definition.url, {
    attribution: definition.attribution,
    maxZoom: definition.maxZoom,
  }).addTo(map)
  if (definition.labels) {
    if (!map.getPane('map-labels')) {
      map.createPane('map-labels')
      map.getPane('map-labels').style.zIndex = '250'
    }
    labelLayer = L.tileLayer(definition.labels, {
      maxZoom: definition.maxZoom,
      pane: 'map-labels',
      attribution: definition.attribution,
    }).addTo(map)
  }

  if (trafficLayer) {
    trafficLayer.remove()
    trafficLayer = null
  }
  if (props.activeLayer === 'traffic' && trafficTileUrl) {
    trafficLayer = L.tileLayer(trafficTileUrl, {
      attribution: trafficAttribution,
      maxZoom: 19,
      opacity: 0.8,
    }).addTo(map)
  }
}

function renderZones() {
  zoneLayers.forEach((layer) => layer.remove())
  zoneLayers = []
  for (const zone of props.zones) {
    if (zone.active === false || !Array.isArray(zone.coordinates)) continue
    const restricted = zone.zone_kind === 'restricted'
    const color = cssVariable(restricted ? '--status-alert' : '--status-moving')
    const isRoute = /linear|route/i.test(String(zone.zone_type))
    if (zone.coordinates.length < (isRoute ? 2 : 3)) continue
    const layer = isRoute
      ? L.polyline(zone.coordinates, { color, weight: 4, opacity: 0.9 })
      : L.polygon(zone.coordinates, { color, fillColor: color, fillOpacity: 0.15, weight: 2 })
    zoneLayers.push(layer.bindTooltip(zone.name || 'Geofence').addTo(map))
  }
}

function renderVehicles() {
  markerLayers.forEach((layer) => layer.remove())
  markerLayers = []
  for (const vehicle of props.vehicles) {
    if (!hasCoordinates(vehicle)) continue
    const latitude = Number(vehicle.latitude)
    const longitude = Number(vehicle.longitude)
    const color = statusColor(vehicle)
    const marker = L.circleMarker([latitude, longitude], {
      radius: vehicle.hasAlert ? 9 : 7,
      color,
      fillColor: color,
      fillOpacity: 0.95,
      weight: 2,
    })
    marker.on('click', () => emit('select-vehicle', vehicle))
    marker.bindTooltip(`${vehicle.plate_number || vehicle.name || 'Vehicle'}${vehicle.speed_kmh == null ? '' : ` · ${vehicle.speed_kmh} km/h`}`)
    marker.addTo(map)
    markerLayers.push(marker)
  }

  if (!fittedInitialBounds) {
    const points = [
      ...props.vehicles.filter(hasCoordinates).map((vehicle) => [Number(vehicle.latitude), Number(vehicle.longitude)]),
      ...props.zones.flatMap((zone) => zone.coordinates || []),
    ].filter(([lat, lng]) => Number.isFinite(lat) && Number.isFinite(lng))
    if (points.length) {
      map.fitBounds(L.latLngBounds(points), { padding: [36, 36], maxZoom: 13 })
      fittedInitialBounds = true
    }
  }
}

watch(() => props.activeLayer, renderBaseLayer)
watch(() => [props.vehicles, props.zones], () => {
  if (!map) return
  renderZones()
  renderVehicles()
}, { deep: true })
watch(() => [props.trackedVehicleId, props.vehicles], ([vehicleId]) => {
  if (vehicleId == null || !map) return
  const vehicle = props.vehicles.find((item) => String(item.vehicle_id) === String(vehicleId))
  if (!vehicle || !hasCoordinates(vehicle)) return
  const latitude = Number(vehicle?.latitude)
  const longitude = Number(vehicle?.longitude)
  map.flyTo([latitude, longitude], 15, { duration: 0.7 })
}, { deep: true })

onMounted(() => {
  map = L.map(mapElement.value, { zoomControl: false }).setView([31.5204, 74.3587], 11)
  L.control.zoom({ position: 'bottomleft' }).addTo(map)
  renderBaseLayer()
  renderZones()
  renderVehicles()
  window.setTimeout(() => map?.invalidateSize(), 0)
})

onBeforeUnmount(() => {
  map?.remove()
  map = null
})
</script>

<template>
  <section class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <header class="flex min-h-12 items-center justify-between border-b border-af-border-subtle px-4">
      <div>
        <h2 class="text-sm font-semibold text-af-text-primary">Real-Time Fleet Map</h2>
        <p class="text-[11px] text-af-text-muted">{{ vehicles.length }} vehicles · {{ zones.filter((zone) => zone.active !== false).length }} active zones</p>
      </div>
      <span class="hidden text-[11px] text-af-text-muted sm:block">Select a marker to inspect</span>
    </header>
    <div class="relative">
      <div ref="mapElement" class="h-[430px] bg-af-bg-sidebar sm:h-[520px]" role="application" aria-label="Interactive live operations fleet map"></div>
      <VehicleMarkerPopup :vehicle="selectedVehicle" />
      <p
        v-if="vehicles.length && !vehicles.some(hasCoordinates)"
        class="absolute right-3 top-3 z-[500] max-w-56 rounded-lg border border-af-border-subtle bg-af-bg-card/95 px-3 py-2 text-[11px] text-af-text-secondary shadow"
      >Fleet records are available, but none currently report map coordinates.</p>
      <div class="absolute bottom-3 left-3 z-[500] rounded-lg border border-af-border-subtle bg-af-bg-card/95 p-3 text-[11px] shadow-lg">
        <strong class="mb-2 block text-af-text-primary">Fleet status</strong>
        <span class="mb-1 flex items-center gap-2"><i class="h-2.5 w-2.5 rounded-full" style="background:var(--status-moving)"></i>On trip</span>
        <span class="mb-1 flex items-center gap-2"><i class="h-2.5 w-2.5 rounded-full" style="background:var(--status-idle)"></i>Idle / maintenance</span>
        <span class="mb-1 flex items-center gap-2"><i class="h-2.5 w-2.5 rounded-full" style="background:var(--status-alert)"></i>Open alert</span>
        <span class="mt-2 flex items-center gap-2 border-t border-af-border-subtle pt-2"><i class="h-2.5 w-2.5 rounded-sm border-2" style="border-color:var(--status-moving)"></i>Allowed zone</span>
        <span class="mt-1 flex items-center gap-2"><i class="h-2.5 w-2.5 rounded-sm border-2" style="border-color:var(--status-alert)"></i>Restricted zone</span>
      </div>
    </div>
  </section>
</template>
