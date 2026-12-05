<script setup>
defineProps({
  demoMode: { type: Boolean, default: false },
  loading: { type: Boolean, default: false },
})

defineEmits(['sync'])
</script>

<template>
  <section class="mb-7 flex flex-col gap-5 md:flex-row md:items-end md:justify-between">
    <div>
      <div class="mb-2 flex flex-wrap items-center gap-3">
        <h1 class="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl xl:text-4xl">
          Fleet operations
        </h1>
        <span
          class="inline-flex items-center gap-2 rounded-full px-3 py-1 text-xs font-semibold"
          :class="demoMode ? 'bg-amber-50 text-amber-800' : 'bg-emerald-50 text-emerald-800'"
        >
          <span class="h-2 w-2 rounded-full" :class="demoMode ? 'bg-amber-500' : 'bg-emerald-500'"></span>
          {{ demoMode ? 'Sample data' : 'Live' }}
        </span>
      </div>
      <p class="max-w-2xl text-sm text-slate-600 sm:text-base">
        Real-time visibility into your vehicles, routes, and operational health.
      </p>
    </div>

    <div class="flex items-center gap-3">
      <span class="hidden text-sm text-af-text-muted sm:inline">
        {{ demoMode ? 'Previewing sample data' : 'Updated moments ago' }}
      </span>
      <button
        type="button"
        class="inline-flex min-h-11 items-center gap-2 rounded-lg bg-af-accent-primary px-4 text-sm font-semibold text-white shadow-sm transition hover:bg-blue-700 disabled:cursor-wait disabled:opacity-70"
        :disabled="loading"
        @click="$emit('sync')"
      >
        <span aria-hidden="true">{{ loading ? '◌' : '↻' }}</span>
        {{ loading ? 'Syncing…' : 'Sync data' }}
      </button>
    </div>
  </section>
</template>
