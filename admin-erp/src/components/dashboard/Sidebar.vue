<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useDashboardStore } from '@/stores/dashboardStore'
import { useAuthStore } from '@/stores/authStore'
import { useGeofenceStore } from '@/stores/geofenceStore'
import { useStaffStore } from '@/stores/staffStore'

defineProps({
  isOpen: { type: Boolean, default: false },
})

const emit = defineEmits(['close'])
const route = useRoute()
const dashboard = useDashboardStore()
const auth = useAuthStore()
const geofence = useGeofenceStore()
const staff = useStaffStore()
const copy = dashboard.content.shell
const navigationItems = computed(() => dashboard.navigationItems.filter((item) => {
  const roleAllowed = !item.roles || item.roles.includes(auth.user?.role)
  const permissions = auth.user?.permissions || []
  const permissionAllowed = !item.permission || auth.user?.role === 'admin' || permissions.includes(item.permission)
  return roleAllowed && permissionAllowed
}))
const systemHealthy = computed(() => dashboard.errors.length === 0 && !geofence.error)

function badgeCount(item) {
  if (item.badgeKey === 'geofenceAlerts') return geofence.openAlertCount
  if (item.badgeKey === 'staffOnDuty') return staff.kpis.onDuty
  if (item.badgeKey === 'lowStock') return staff.parts.filter((part) => part.quantity <= part.low_stock_threshold).length
  return 0
}

const icons = {
  grid: '▦',
  fleet: '▰',
  map: '⌖',
  shield: '◉',
  check: '✓',
  chart: '▥',
  fuel: '◷',
  tool: '⚙',
  users: '♙',
  settings: '⚙',
}
</script>

<template>
  <div v-if="isOpen" class="fixed inset-0 z-40 bg-af-bg-sidebar/50 lg:hidden" @click="emit('close')"></div>
  <aside
    class="fixed inset-y-0 left-0 z-50 flex w-72 flex-col bg-af-bg-sidebar text-af-text-inverse shadow-xl transition-transform duration-200 print:hidden lg:translate-x-0"
    :class="isOpen ? 'translate-x-0' : '-translate-x-full'"
  >
    <RouterLink :to="{ name: 'dashboard' }" class="flex h-[98px] items-center gap-3 border-b border-af-text-inverse/10 px-6" @click="emit('close')">
      <span class="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-af-accent-primary text-xl font-bold text-af-text-inverse">{{ copy.brandMonogram }}</span>
      <span>
        <span class="block text-lg font-semibold leading-tight">{{ copy.brand }}</span>
        <span class="mt-1 block text-xs text-af-text-inverse/75">{{ copy.brandSubtitle }}</span>
      </span>
    </RouterLink>

    <nav class="flex-1 space-y-1 overflow-y-auto px-3 py-5" :aria-label="copy.navigationLabel">
      <RouterLink
        v-for="item in navigationItems"
        :key="`${item.route}-${item.label}`"
        :to="{ name: item.route }"
        class="flex min-h-12 items-center gap-3 rounded-lg px-3 text-sm font-medium transition-colors"
        :class="route.name === item.route && (route.name !== 'dashboard' || item.label === copy.dashboardNavigationLabel)
          ? 'bg-af-accent-primary text-af-text-inverse shadow-sm'
          : 'text-af-text-inverse/85 hover:bg-af-text-inverse/10 hover:text-af-text-inverse'"
        @click="emit('close')"
      >
        <span class="w-5 text-center text-lg" aria-hidden="true">{{ icons[item.icon] }}</span>
        <span class="min-w-0 flex-1">{{ item.label }}</span>
        <span
          v-if="badgeCount(item)"
          class="rounded-full bg-af-accent-danger px-2 py-0.5 text-[10px] font-semibold text-af-text-inverse"
          :aria-label="`${badgeCount(item)} active alerts`"
        >{{ badgeCount(item) }}</span>
      </RouterLink>
    </nav>

    <div class="mx-4 mb-5 flex items-center gap-3 rounded-lg border border-af-text-inverse/10 bg-af-text-inverse/5 px-4 py-3">
      <span class="h-2.5 w-2.5 shrink-0 rounded-full" :class="systemHealthy ? 'bg-af-accent-success' : 'bg-af-accent-warning'"></span>
      <span>
        <strong class="block text-sm font-semibold text-af-text-inverse">{{ systemHealthy ? copy.systemOnline : 'System attention' }}</strong>
        <span class="mt-0.5 block text-xs text-af-text-inverse/75">{{ systemHealthy ? copy.allSystemsOperational : 'Some data is unavailable' }}</span>
      </span>
    </div>
  </aside>
</template>
