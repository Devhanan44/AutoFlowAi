<script setup>
import { reactive, ref, watch } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  zone: { type: Object, default: null },
  saving: { type: Boolean, default: false },
})
const emit = defineEmits(['close', 'save'])
const form = reactive({ name: '', zone_type: 'Polygon', zone_kind: 'allowed', coordinates: '', max_speed_kmh: 50, assigned_vehicles: 0, active: true })
const error = ref('')
const minimumPoints = () => /linear|route/i.test(form.zone_type) ? 2 : 3

watch(() => [props.open, props.zone], () => {
  if (!props.open) return
  error.value = ''
  Object.assign(form, {
    name: props.zone?.name || '',
    zone_type: props.zone?.zone_type || 'Polygon',
    zone_kind: props.zone?.zone_kind || 'allowed',
    coordinates: Array.isArray(props.zone?.coordinates) ? props.zone.coordinates.map((point) => point.join(',')).join('; ') : '',
    max_speed_kmh: props.zone?.max_speed_kmh ?? 50,
    assigned_vehicles: props.zone?.assigned_vehicles ?? 0,
    active: props.zone?.active ?? true,
  })
}, { immediate: true })

function submit() {
  error.value = ''
  const coordinates = form.coordinates.split(';').filter((pair) => pair.trim()).map((pair) => pair.split(',').map(Number))
  if (coordinates.length < minimumPoints()) {
    error.value = `Add at least ${minimumPoints()} boundary points.`
    return
  }
  if (coordinates.some((point) => point.length !== 2 || point.some((value) => !Number.isFinite(value)))) {
    error.value = 'Enter each boundary point as latitude,longitude.'
    return
  }
  if (coordinates.some(([lat, lng]) => lat < -90 || lat > 90 || lng < -180 || lng > 180)) {
    error.value = 'Coordinates must be valid latitude and longitude values.'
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
    assigned_vehicles: Number(form.assigned_vehicles),
    active: form.active,
  })
}
</script>

<template>
  <div v-if="open" class="fixed inset-0 z-[1100] grid place-items-center bg-af-bg-sidebar/50 p-4" @click.self="emit('close')">
    <section class="max-h-[90vh] w-full max-w-xl overflow-y-auto rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-2xl" role="dialog" aria-modal="true" :aria-label="zone ? 'Edit geofence' : 'Create geofence'">
      <header class="mb-5 flex items-center justify-between">
        <div><h2 class="text-lg font-semibold text-af-text-primary">{{ zone ? 'Geofence settings' : 'Create geofence' }}</h2><p class="mt-1 text-xs text-af-text-muted">Configure the monitored area and speed policy.</p></div>
        <button type="button" class="grid h-8 w-8 place-items-center rounded-md text-xl text-af-text-muted hover:bg-af-bg-subtle" aria-label="Close dialog" @click="emit('close')">×</button>
      </header>
      <form class="grid gap-4" @submit.prevent="submit">
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Zone name
          <input v-model.trim="form.name" required maxlength="120" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary outline-none focus:border-af-accent-primary" />
        </label>
        <div class="grid gap-4 sm:grid-cols-2">
          <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Boundary type
            <select v-model="form.zone_type" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"><option>Polygon</option><option>Linear Route</option><option>Circular</option></select>
          </label>
          <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Speed limit (km/h)
            <input v-model.number="form.max_speed_kmh" type="number" min="1" required class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary" />
          </label>
        </div>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Zone policy
          <select v-model="form.zone_kind" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"><option value="allowed">Allowed area</option><option value="restricted">Restricted area</option></select>
        </label>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">Boundary coordinates <span class="font-normal text-af-text-muted">Latitude,longitude pairs separated by semicolons (minimum {{ minimumPoints() }} points)</span>
          <textarea v-model.trim="form.coordinates" rows="3" placeholder="31.52,74.35; 31.54,74.38; 31.50,74.40" class="rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-sm text-af-text-primary"></textarea>
        </label>
        <label class="flex items-center gap-2 text-sm text-af-text-secondary"><input v-model="form.active" type="checkbox" class="accent-af-accent-primary" />Geofence active</label>
        <p v-if="error" class="text-xs text-af-accent-danger">{{ error }}</p>
        <footer class="mt-2 flex justify-end gap-2 border-t border-af-border-subtle pt-4">
          <button type="button" class="rounded-lg border border-af-border-subtle px-4 py-2 text-sm text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('close')">Cancel</button>
          <button type="submit" class="rounded-lg bg-af-accent-primary px-4 py-2 text-sm font-semibold text-af-text-inverse disabled:opacity-50" :disabled="saving || !form.name.trim() || form.coordinates.split(';').filter((pair) => pair.trim()).length < minimumPoints()">{{ saving ? 'Saving…' : zone ? 'Save changes' : 'Create zone' }}</button>
        </footer>
      </form>
    </section>
  </div>
</template>
