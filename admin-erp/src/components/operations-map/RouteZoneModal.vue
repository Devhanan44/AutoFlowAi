<script setup>
import { reactive, ref, watch } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'save'])
const form = reactive({ name: '', zone_type: 'Polygon', zone_kind: 'allowed', coordinates: '', max_speed_kmh: 50 })
const error = ref('')
const minimumPoints = () => /linear|route/i.test(form.zone_type) ? 2 : 3

watch(() => props.open, (open) => {
  if (!open) return
  Object.assign(form, { name: '', zone_type: 'Polygon', zone_kind: 'allowed', coordinates: '', max_speed_kmh: 50 })
  error.value = ''
})

function submit() {
  error.value = ''
  const coordinates = form.coordinates.split(';').filter((pair) => pair.trim()).map((pair) => pair.split(',').map(Number))
  if (coordinates.length < minimumPoints()) {
    error.value = `Enter at least ${minimumPoints()} latitude,longitude points.`
    return
  }
  if (coordinates.some((point) => point.length !== 2 || point.some((value) => !Number.isFinite(value)))) {
    error.value = 'Use latitude,longitude for each point and separate points with semicolons.'
    return
  }
  if (coordinates.some(([lat, lng]) => lat < -90 || lat > 90 || lng < -180 || lng > 180)) {
    error.value = 'Coordinates must be within valid latitude and longitude ranges.'
    return
  }
  if (!Number.isInteger(Number(form.max_speed_kmh)) || Number(form.max_speed_kmh) < 1) {
    error.value = 'Speed limit must be a positive whole number.'
    return
  }
  emit('save', {
    name: form.name.trim(),
    zone_type: form.zone_type,
    zone_kind: form.zone_kind,
    coordinates,
    max_speed_kmh: Number(form.max_speed_kmh),
    active: true,
    assigned_vehicles: 0,
  })
}
</script>

<template>
  <div v-if="open" class="fixed inset-0 z-[1100] grid place-items-center bg-af-bg-sidebar/50 p-4" @click.self="emit('close')">
    <section class="max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-2xl" role="dialog" aria-modal="true" aria-labelledby="route-zone-title">
      <header class="mb-5 flex items-center justify-between">
        <div><h2 id="route-zone-title" class="text-lg font-semibold text-af-text-primary">Add Route / Zone</h2><p class="mt-1 text-xs text-af-text-muted">Create a fleet boundary stored by the geofence service.</p></div>
        <button type="button" class="grid h-8 w-8 place-items-center rounded-md text-xl text-af-text-muted hover:bg-af-bg-subtle" aria-label="Close dialog" @click="emit('close')">×</button>
      </header>
      <form class="grid gap-4" @submit.prevent="submit">
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Name
          <input v-model.trim="form.name" required maxlength="120" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary outline-none focus:border-af-accent-primary" />
        </label>
        <div class="grid gap-4 sm:grid-cols-3">
          <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Shape
            <select v-model="form.zone_type" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"><option>Polygon</option><option>Linear Route</option></select>
          </label>
          <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Policy
            <select v-model="form.zone_kind" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"><option value="allowed">Allowed</option><option value="restricted">Restricted</option></select>
          </label>
          <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Speed limit (km/h)
            <input v-model.number="form.max_speed_kmh" type="number" min="1" step="1" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" />
          </label>
        </div>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Boundary coordinates
          <span class="font-normal text-af-text-muted">Latitude,longitude pairs separated by semicolons · minimum {{ minimumPoints() }} points</span>
          <textarea v-model.trim="form.coordinates" rows="4" placeholder="31.5204,74.3587; 31.54,74.38; 31.50,74.40" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"></textarea>
        </label>
        <p v-if="error" class="text-xs text-af-accent-danger" role="alert">{{ error }}</p>
        <footer class="flex justify-end gap-2 border-t border-af-border-subtle pt-4">
          <button type="button" class="rounded-lg border border-af-border-subtle px-4 py-2 text-sm text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('close')">Cancel</button>
          <button type="submit" class="rounded-lg bg-af-accent-primary px-4 py-2 text-sm font-semibold text-af-text-inverse disabled:opacity-50" :disabled="saving || !form.name.trim()">{{ saving ? 'Saving…' : 'Create route / zone' }}</button>
        </footer>
      </form>
    </section>
  </div>
</template>
