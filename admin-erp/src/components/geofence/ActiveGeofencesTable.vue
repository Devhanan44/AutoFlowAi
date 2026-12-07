<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  zones: { type: Array, default: () => [] },
  alerts: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  busyZoneId: { type: [Number, String], default: null },
})
const emit = defineEmits(['edit', 'toggle'])
const activeTab = ref('all')
const search = ref('')
const page = ref(1)
const pageSize = 5

const filteredZones = computed(() => {
  const query = search.value.trim().toLowerCase()
  return props.zones.filter((zone) => {
    const breached = props.alerts.some((alert) =>
      String(alert.zone_id) === String(zone.id) && alert.status !== 'acknowledged',
    )
    const matchesTab = activeTab.value === 'all'
      || (activeTab.value === 'active' && zone.active)
      || (activeTab.value === 'breached' && breached)
    return matchesTab && (!query || `${zone.name} ${zone.zone_type}`.toLowerCase().includes(query))
  })
})
const pageCount = computed(() => Math.max(1, Math.ceil(filteredZones.value.length / pageSize)))
const pageItems = computed(() => filteredZones.value.slice((page.value - 1) * pageSize, page.value * pageSize))

watch([activeTab, search], () => { page.value = 1 })
watch(pageCount, (count) => { if (page.value > count) page.value = count })

function isBreached(zone) {
  return props.alerts.some((alert) =>
    String(alert.zone_id) === String(zone.id) && alert.status !== 'acknowledged',
  )
}
</script>

<template>
  <section class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <header class="flex flex-col gap-3 border-b border-af-border-subtle px-4 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-5">
      <div>
        <h2 class="text-base font-semibold text-af-text-primary">Active Geofences</h2>
        <p class="mt-1 text-xs text-af-text-muted">{{ filteredZones.length }} zones · updated from fleet service</p>
      </div>
      <div class="flex flex-wrap items-center gap-2">
        <label class="flex h-9 min-w-36 items-center gap-2 rounded-lg border border-af-border-subtle px-2.5">
          <span class="text-af-text-muted">⌕</span>
          <input v-model="search" class="w-full bg-transparent text-xs outline-none placeholder:text-af-text-muted" type="search" placeholder="Search zones" aria-label="Search geofences" />
        </label>
        <div class="flex rounded-lg border border-af-border-subtle p-0.5" role="tablist" aria-label="Filter geofences">
          <button v-for="tab in [{ id: 'all', label: 'All Zones' }, { id: 'active', label: 'Active' }, { id: 'breached', label: 'Breached' }]" :key="tab.id" type="button" role="tab" :aria-selected="activeTab === tab.id" class="rounded-md px-2.5 py-1.5 text-xs font-medium" :class="activeTab === tab.id ? 'bg-af-bg-subtle text-af-text-primary shadow-sm' : 'text-af-text-muted hover:text-af-text-primary'" @click="activeTab = tab.id">{{ tab.label }}</button>
        </div>
      </div>
    </header>
    <div class="overflow-x-auto">
      <table class="w-full min-w-[760px] border-collapse text-left text-sm">
        <thead class="bg-af-bg-subtle text-xs font-semibold text-af-text-secondary">
          <tr>
            <th class="px-5 py-3">Zone name</th>
            <th class="px-4 py-3">Type</th>
            <th class="px-4 py-3">Assigned vehicles</th>
            <th class="px-4 py-3">Speed limit</th>
            <th class="px-4 py-3">Status</th>
            <th class="px-5 py-3 text-right">Actions</th>
          </tr>
        </thead>
        <tbody class="divide-y divide-af-border-subtle">
          <tr v-for="zone in pageItems" :key="zone.id" class="hover:bg-af-bg-subtle/60">
            <td class="px-5 py-3.5 font-medium text-af-text-primary">{{ zone.name }}</td>
            <td class="px-4 py-3.5 text-af-text-secondary">{{ zone.zone_type || 'Polygon' }}</td>
            <td class="px-4 py-3.5 text-af-text-secondary">{{ zone.assigned_vehicles ?? 0 }}</td>
            <td class="px-4 py-3.5 text-af-text-secondary">{{ zone.max_speed_kmh ?? '—' }}<span v-if="zone.max_speed_kmh"> km/h</span></td>
            <td class="px-4 py-3.5">
              <span v-if="isBreached(zone)" class="mr-2 rounded-full bg-af-accent-danger-soft px-2 py-1 text-[10px] font-semibold text-af-accent-danger">Breached</span>
              <button
                type="button"
                role="switch"
                :aria-checked="Boolean(zone.active)"
                :aria-label="`${zone.active ? 'Deactivate' : 'Activate'} ${zone.name}`"
                class="relative inline-flex h-5 w-9 items-center rounded-full transition-colors disabled:opacity-50"
                :class="zone.active ? 'bg-af-accent-success' : 'bg-af-border-strong'"
                :disabled="String(busyZoneId) === String(zone.id)"
                @click="emit('toggle', zone)"
              ><span class="inline-block h-4 w-4 transform rounded-full bg-white shadow transition-transform" :class="zone.active ? 'translate-x-4' : 'translate-x-0.5'"></span></button>
              <span class="ml-1.5 text-xs" :class="zone.active ? 'text-af-text-primary' : 'text-af-text-muted'">{{ zone.active ? 'Active' : 'Inactive' }}</span>
            </td>
            <td class="px-5 py-3.5 text-right">
              <button type="button" class="font-medium text-af-accent-primary hover:underline" @click="emit('edit', zone)">⚙ Edit / Settings</button>
            </td>
          </tr>
          <tr v-if="!pageItems.length">
            <td colspan="6" class="px-5 py-12 text-center text-sm text-af-text-muted">{{ loading ? 'Loading geofences…' : search ? 'No zones match your search.' : 'No geofences have been configured yet.' }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <footer class="flex items-center justify-between border-t border-af-border-subtle px-4 py-3 text-xs text-af-text-muted sm:px-5">
      <span>{{ filteredZones.length ? `${(page - 1) * pageSize + 1}–${Math.min(page * pageSize, filteredZones.length)} of ${filteredZones.length} zones` : '0 zones' }}</span>
      <div class="flex items-center gap-2">
        <button type="button" class="grid h-8 w-8 place-items-center rounded-md border border-af-border-subtle disabled:opacity-40" aria-label="Previous page" :disabled="page <= 1" @click="page--">‹</button>
        <span>Page {{ page }} of {{ pageCount }}</span>
        <button type="button" class="grid h-8 w-8 place-items-center rounded-md border border-af-border-subtle disabled:opacity-40" aria-label="Next page" :disabled="page >= pageCount" @click="page++">›</button>
      </div>
    </footer>
  </section>
</template>
