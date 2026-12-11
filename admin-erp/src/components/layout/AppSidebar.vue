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
const navigationItems = computed(() =>
  dashboard.navigationItems.filter((item) => {
    const roleAllowed = !item.roles || item.roles.includes(auth.user?.role)
    const permissions = auth.user?.permissions || []
    const permissionAllowed =
      !item.permission || auth.user?.role === 'admin' || permissions.includes(item.permission)
    return roleAllowed && permissionAllowed
  }),
)
const systemHealthy = computed(() => dashboard.errors.length === 0 && !geofence.error)

function badgeCount(item) {
  if (item.badgeKey === 'geofenceAlerts') return geofence.openAlertCount
  if (item.badgeKey === 'staffOnDuty') return staff.kpis.onDuty
  if (item.badgeKey === 'lowStock') {
    return staff.parts.filter((part) => part.quantity <= part.low_stock_threshold).length
  }
  return 0
}

function isActiveItem(item) {
  if (route.name !== item.route) return false
  if (route.name === 'dashboard') return item.label === copy.dashboardNavigationLabel
  return true
}
</script>

<template>
  <div
    v-if="isOpen"
    class="fixed inset-0 z-40 bg-af-bg-sidebar/50 lg:hidden"
    @click="emit('close')"
  ></div>
  <aside
    class="fixed inset-y-0 left-0 z-50 flex w-72 flex-col bg-sidebar text-af-text-inverse shadow-xl transition-transform duration-200 print:hidden lg:translate-x-0"
    :class="isOpen ? 'translate-x-0' : '-translate-x-full'"
  >
    <RouterLink
      :to="{ name: 'dashboard' }"
      class="flex h-[84px] shrink-0 items-center gap-3 border-b border-af-text-inverse/10 px-6"
      @click="emit('close')"
    >
      <span
        class="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-af-accent-primary text-lg font-bold text-af-text-inverse shadow-sm"
      >
        {{ copy.brandMonogram }}
      </span>
      <span>
        <span class="block text-base font-semibold leading-tight">{{ copy.brand }}</span>
        <span class="mt-0.5 block text-xs text-af-text-inverse/75">{{ copy.brandSubtitle }}</span>
      </span>
    </RouterLink>

    <nav class="min-h-0 flex-1 space-y-1 overflow-y-auto px-3 py-3" :aria-label="copy.navigationLabel">
      <RouterLink
        v-for="item in navigationItems"
        :key="`${item.route}-${item.label}`"
        :to="{ name: item.route }"
        class="flex min-h-10 items-center gap-3 rounded-lg px-3.5 py-2 text-sm font-medium transition-colors"
        :class="
          isActiveItem(item)
            ? 'bg-af-accent-primary text-af-text-inverse shadow-sm'
            : 'text-af-text-inverse/80 hover:bg-af-text-inverse/10 hover:text-af-text-inverse'
        "
        @click="emit('close')"
      >
        <span class="grid h-5 w-5 shrink-0 place-items-center" aria-hidden="true">
          <svg v-if="item.icon === 'grid'" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
            <rect x="3" y="3" width="6" height="6" rx="1.2" />
            <rect x="11" y="3" width="6" height="6" rx="1.2" />
            <rect x="3" y="11" width="6" height="6" rx="1.2" />
            <rect x="11" y="11" width="6" height="6" rx="1.2" />
          </svg>
          <svg v-else-if="item.icon === 'fleet'" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
            <path d="M3 12.5V8.8a1.5 1.5 0 0 1 .7-1.27L6 6h8l2.3 1.53a1.5 1.5 0 0 1 .7 1.27v3.7M4 13.5h12M5.5 15.5a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3ZM14.5 15.5a1.5 1.5 0 1 0 0-3 1.5 1.5 0 0 0 0 3Z" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
          <svg v-else-if="item.icon === 'map'" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
            <path d="M10 17s5-4.35 5-8.5a5 5 0 1 0-10 0C5 12.65 10 17 10 17Z" />
            <circle cx="10" cy="8.5" r="1.75" />
          </svg>
          <svg v-else-if="item.icon === 'shield'" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
            <circle cx="10" cy="10" r="7" />
            <circle cx="10" cy="10" r="2.5" />
          </svg>
          <svg v-else-if="item.icon === 'check'" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.85">
            <path d="M4.5 10.5 8 14l7.5-8" stroke-linecap="round" stroke-linejoin="round" />
          </svg>
          <svg v-else-if="item.icon === 'users'" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
            <circle cx="8" cy="6.5" r="2.75" />
            <path d="M3.5 16a4.5 4.5 0 0 1 9 0M13.5 8.5a2.25 2.25 0 1 0 0-4.5M16.5 16a3.5 3.5 0 0 0-2.5-3.35" stroke-linecap="round" />
          </svg>
          <svg v-else-if="item.icon === 'chart'" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
            <rect x="3" y="3" width="14" height="14" rx="2" />
            <path d="M7 13V9.5M10 13V7M13 13v-2" stroke-linecap="round" />
          </svg>
          <svg v-else-if="item.icon === 'fuel'" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
            <circle cx="10" cy="10" r="7" />
            <path d="M10 6v4l2.8 1.6" stroke-linecap="round" />
          </svg>
          <svg v-else viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
            <circle cx="10" cy="10" r="2.5" />
            <path d="M10 3.2v1.6M10 15.2v1.6M3.2 10h1.6M15.2 10h1.6M5.2 5.2l1.1 1.1M13.7 13.7l1.1 1.1M14.8 5.2l-1.1 1.1M6.3 13.7l-1.1 1.1" stroke-linecap="round" />
          </svg>
        </span>
        <span class="min-w-0 flex-1 truncate">{{ item.label }}</span>
        <span
          v-if="badgeCount(item)"
          class="rounded-full bg-af-accent-danger px-2 py-0.5 text-[10px] font-semibold text-af-text-inverse"
          :aria-label="`${badgeCount(item)} active alerts`"
        >
          {{ badgeCount(item) }}
        </span>
      </RouterLink>
    </nav>

    <div class="shrink-0 bg-sidebar px-4 pb-4 pt-2">
      <div class="flex items-center gap-3 rounded-lg border border-af-text-inverse/10 bg-af-text-inverse/5 px-4 py-3">
        <span
          class="h-2.5 w-2.5 shrink-0 rounded-full"
          :class="systemHealthy ? 'bg-status-success' : 'bg-status-warning'"
        ></span>
        <span>
          <strong class="block text-sm font-semibold text-af-text-inverse">
            {{ systemHealthy ? copy.systemOnline : 'System attention' }}
          </strong>
          <span class="mt-0.5 block text-xs text-af-text-inverse/75">
            {{ systemHealthy ? copy.allSystemsOperational : 'Some data is unavailable' }}
          </span>
        </span>
      </div>
    </div>
  </aside>
</template>
