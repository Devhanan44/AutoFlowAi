<script setup>
import { useDashboardStore } from '@/stores/dashboardStore'

defineEmits(['toggle-menu'])

const dashboard = useDashboardStore()
</script>

<template>
  <header class="sticky top-0 z-30 flex h-[72px] items-center gap-4 border-b border-af-border-subtle bg-white/95 px-4 backdrop-blur-sm sm:px-6 lg:px-8">
    <button
      type="button"
      class="grid h-10 w-10 shrink-0 place-items-center rounded-lg border border-af-border-subtle text-xl text-af-text-primary lg:hidden"
      aria-label="Open navigation"
      @click="$emit('toggle-menu')"
    >
      ☰
    </button>

    <label class="flex h-11 min-w-0 max-w-xl flex-1 items-center gap-3 rounded-lg border border-af-border-subtle bg-slate-50 px-4 text-af-text-muted focus-within:border-af-accent-primary focus-within:bg-white">
      <span class="text-xl" aria-hidden="true">⌕</span>
      <input
        v-model="dashboard.searchQuery"
        class="w-full bg-transparent text-sm text-af-text-primary outline-none placeholder:text-af-text-muted"
        placeholder="Search vehicles, drivers, locations..."
        type="search"
      />
    </label>

    <div class="ml-auto flex shrink-0 items-center gap-3 sm:gap-5">
      <button type="button" class="relative grid h-10 w-10 place-items-center rounded-lg text-lg text-af-text-muted hover:bg-slate-100" aria-label="Notifications">
        ♧
        <span class="absolute right-2 top-2 h-2 w-2 rounded-full bg-af-accent-danger"></span>
      </button>
      <div class="hidden h-9 w-px bg-af-border-subtle sm:block"></div>
      <div class="grid h-10 w-10 place-items-center rounded-full bg-blue-100 text-sm font-semibold text-blue-800">
        {{ dashboard.profile.initials || 'OA' }}
      </div>
      <div class="hidden sm:block">
        <p class="text-sm font-semibold text-af-text-primary">{{ dashboard.profile.name || 'Operations Admin' }}</p>
        <p class="text-xs text-af-text-muted">{{ dashboard.profile.role || 'Fleet Manager' }}</p>
      </div>
      <span class="hidden text-af-text-muted sm:inline" aria-hidden="true">⌄</span>
    </div>
  </header>
</template>
