<script setup>
import { computed } from 'vue'
import { usePagedSearch } from '@/composables/usePagedSearch'
import ComplianceDialog from '@/components/compliance/ComplianceDialog.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  alerts: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  resolvingId: { type: [Number, String], default: null },
})
const emit = defineEmits(['close', 'resolve'])
const alertItems = computed(() => props.alerts)
const { query, page, pageCount, filteredItems, pageItems, previousPage, nextPage } = usePagedSearch(
  alertItems,
  (item) => `${item.title} ${item.entity_label} ${item.category} ${item.description}`,
  5,
)
</script>

<template>
  <ComplianceDialog :open="open" title="Critical alerts & violations" @close="emit('close')">
    <label class="flex h-10 items-center gap-2 rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 text-af-text-muted focus-within:border-af-accent-primary">
      <span aria-hidden="true">⌕</span>
      <input v-model="query" type="search" class="w-full bg-transparent text-sm text-af-text-primary outline-none" placeholder="Search alerts" aria-label="Search alerts" />
    </label>
    <div v-if="loading" class="mt-4 space-y-3" aria-label="Loading alerts">
      <div v-for="index in 3" :key="index" class="h-20 animate-pulse rounded-lg bg-af-bg-subtle"></div>
    </div>
    <div v-else-if="pageItems.length" class="mt-4 space-y-3">
      <article v-for="alert in pageItems" :key="alert.id" class="rounded-lg border border-af-border-subtle p-4">
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div class="min-w-0">
            <p class="font-semibold text-af-text-primary">{{ alert.title }}</p>
            <p class="mt-1 text-sm text-af-text-secondary">{{ alert.entity_label }} · {{ alert.category.replaceAll('_', ' ') }}</p>
          </div>
          <span class="rounded-full px-2.5 py-1 text-xs font-semibold capitalize" :class="alert.severity === 'critical' ? 'bg-af-accent-danger-soft text-af-accent-danger' : 'bg-af-accent-warning-soft text-af-accent-warning'">
            {{ alert.severity }}
          </span>
        </div>
        <p v-if="alert.description" class="mt-3 text-sm leading-6 text-af-text-secondary">{{ alert.description }}</p>
        <div class="mt-3 flex items-center justify-between gap-3">
          <span class="text-xs text-af-text-muted">{{ new Date(alert.created_at).toLocaleString() }}</span>
          <button
            type="button"
            class="rounded-lg bg-af-accent-primary px-3 py-2 text-sm font-semibold text-af-text-inverse disabled:opacity-60"
            :disabled="resolvingId === alert.id"
            @click="emit('resolve', alert.id)"
          >
            {{ resolvingId === alert.id ? 'Resolving…' : 'Resolve' }}
          </button>
        </div>
      </article>
      <div v-if="pageCount > 1" class="flex items-center justify-between pt-2 text-xs text-af-text-muted">
        <span>{{ filteredItems.length }} alerts · Page {{ page }} of {{ pageCount }}</span>
        <span class="flex gap-2">
          <button type="button" class="rounded border border-af-border-subtle px-2 py-1 disabled:opacity-40" :disabled="page === 1" @click="previousPage">Previous</button>
          <button type="button" class="rounded border border-af-border-subtle px-2 py-1 disabled:opacity-40" :disabled="page === pageCount" @click="nextPage">Next</button>
        </span>
      </div>
    </div>
    <p v-else class="mt-5 rounded-lg bg-af-bg-subtle px-4 py-6 text-center text-sm text-af-text-muted">
      {{ alerts.length ? 'No alerts match your search.' : 'No open alerts in this category.' }}
    </p>
  </ComplianceDialog>
</template>
