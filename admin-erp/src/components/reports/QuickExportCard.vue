<script setup>
defineProps({
  reports: { type: Array, required: true },
})

defineEmits(['export-item'])

function pillClass(format) {
  return format === 'PDF'
    ? 'bg-af-accent-danger-soft text-status-danger hover:opacity-85'
    : 'bg-af-accent-success-soft text-status-success hover:opacity-85'
}
</script>

<template>
  <section class="flex flex-col rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-sm">
    <h2 class="text-sm font-semibold text-af-text-primary">Quick Export &amp; Compliance Reports</h2>

    <ul class="mt-4 space-y-2.5">
      <li
        v-for="item in reports"
        :key="item.id"
        class="flex items-center justify-between gap-3 rounded-lg border border-af-border-subtle bg-af-bg-surface px-3.5 py-3 transition hover:border-af-border-strong hover:bg-af-bg-subtle/50"
      >
        <div class="flex min-w-0 items-center gap-3">
          <span class="grid h-8 w-8 shrink-0 place-items-center rounded-lg bg-af-bg-subtle text-af-text-secondary" aria-hidden="true">
            <svg v-if="item.icon === 'tax'" width="16" height="16" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
              <path d="M5 3.5h6.5L15 7v9.5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-12a1 1 0 0 1 1-1Z" />
              <path d="M7.5 10.5h5M7.5 13.5h3.5" stroke-linecap="round" />
            </svg>
            <svg v-else-if="item.icon === 'ledger'" width="16" height="16" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
              <rect x="4" y="3.5" width="12" height="13" rx="1.5" />
              <path d="M7 7.5h6M7 10.5h6M7 13.5h4" stroke-linecap="round" />
            </svg>
            <svg v-else-if="item.icon === 'toll'" width="16" height="16" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
              <path d="M4 16V7l6-3.5L16 7v9M4 11h12M8 7v9M12 7v9" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
            <svg v-else width="16" height="16" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75">
              <path d="M5 3.5h6.5L15 7v9.5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-12a1 1 0 0 1 1-1Z" />
              <path d="M8 9.5h4v4H8z" />
            </svg>
          </span>
          <div class="min-w-0">
            <p class="truncate text-xs font-medium text-af-text-primary">{{ item.title }}</p>
            <p class="truncate text-[10px] text-af-text-muted">{{ item.subtitle }}</p>
          </div>
        </div>

        <div class="flex shrink-0 items-center gap-1.5">
          <button
            v-for="format in item.formats"
            :key="format"
            type="button"
            class="rounded px-2 py-0.5 text-[10px] font-semibold transition"
            :class="pillClass(format)"
            :aria-label="`Export ${item.title} as ${format}`"
            @click="$emit('export-item', { reportId: item.id, format })"
          >
            {{ format }}
          </button>
          <button
            type="button"
            class="ml-0.5 grid h-7 w-7 place-items-center rounded-md text-af-text-muted transition hover:bg-af-bg-subtle hover:text-af-text-primary"
            :aria-label="`Download ${item.title}`"
            @click="$emit('export-item', { reportId: item.id, format: item.formats[0] })"
          >
            <svg width="16" height="16" viewBox="0 0 20 20" class="h-4 w-4" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true">
              <path d="M10 3.5v9m0 0-3-3m3 3 3-3M4.5 14.5v1.25A1.25 1.25 0 0 0 5.75 17h8.5a1.25 1.25 0 0 0 1.25-1.25V14.5" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
          </button>
        </div>
      </li>
    </ul>
  </section>
</template>
