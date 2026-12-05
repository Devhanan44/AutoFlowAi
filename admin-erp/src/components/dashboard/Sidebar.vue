<script setup>
import { useRoute } from 'vue-router'
import { useDashboardStore } from '@/stores/dashboardStore'

defineProps({
  isOpen: { type: Boolean, default: false },
})

const emit = defineEmits(['close'])
const route = useRoute()
const dashboard = useDashboardStore()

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
  <div v-if="isOpen" class="fixed inset-0 z-40 bg-slate-950/50 lg:hidden" @click="emit('close')"></div>
  <aside
    class="fixed inset-y-0 left-0 z-50 flex w-64 flex-col bg-af-bg-sidebar text-white shadow-xl transition-transform duration-200 lg:translate-x-0"
    :class="isOpen ? 'translate-x-0' : '-translate-x-full'"
  >
    <RouterLink :to="{ name: 'dashboard' }" class="flex h-[84px] items-center gap-3 border-b border-white/10 px-6" @click="emit('close')">
      <span class="grid h-11 w-11 shrink-0 place-items-center rounded-xl bg-af-accent-primary text-xl font-bold text-white">A</span>
      <span>
        <span class="block text-lg font-semibold leading-tight">AutoFlow AI</span>
        <span class="mt-1 block text-xs text-slate-300">Fleet Operations Platform</span>
      </span>
    </RouterLink>

    <nav class="flex-1 space-y-1 overflow-y-auto px-3 py-5" aria-label="Primary navigation">
      <RouterLink
        v-for="item in dashboard.navigationItems"
        :key="`${item.route}-${item.label}`"
        :to="{ name: item.route }"
        class="flex min-h-12 items-center gap-3 rounded-lg px-3 text-sm font-medium transition-colors"
        :class="route.name === item.route && item.label === 'Dashboard'
          ? 'bg-af-accent-primary text-white shadow-sm'
          : 'text-slate-200 hover:bg-white/10 hover:text-white'"
        @click="emit('close')"
      >
        <span class="w-5 text-center text-lg" aria-hidden="true">{{ icons[item.icon] }}</span>
        <span>{{ item.label }}</span>
      </RouterLink>
    </nav>

    <div class="mx-4 mb-5 flex items-center gap-3 rounded-lg border border-white/10 bg-white/5 px-4 py-3">
      <span class="h-2.5 w-2.5 shrink-0 rounded-full bg-emerald-400"></span>
      <span>
        <strong class="block text-sm font-semibold text-white">System online</strong>
        <span class="mt-0.5 block text-xs text-slate-300">All systems operational</span>
      </span>
    </div>
  </aside>
</template>
