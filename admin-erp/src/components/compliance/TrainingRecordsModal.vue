<script setup>
import { computed } from 'vue'
import { usePagedSearch } from '@/composables/usePagedSearch'
import ComplianceDialog from '@/components/compliance/ComplianceDialog.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  records: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  completingId: { type: [Number, String], default: null },
})
const emit = defineEmits(['close', 'complete'])
const items = computed(() => props.records)
const { query, page, pageCount, filteredItems, pageItems, previousPage, nextPage } = usePagedSearch(
  items,
  (item) => `${item.course_title} ${item.driver_name} ${item.status}`,
  6,
)
</script>

<template>
  <ComplianceDialog :open="open" title="Training records" @close="emit('close')">
    <label class="flex h-10 items-center gap-2 rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 text-af-text-muted focus-within:border-af-accent-primary">
      <span aria-hidden="true">⌕</span>
      <input v-model="query" type="search" class="w-full bg-transparent text-sm text-af-text-primary outline-none" placeholder="Search drivers or courses" aria-label="Search training records" />
    </label>
    <div v-if="loading" class="mt-4 space-y-3" aria-label="Loading training records">
      <div v-for="index in 4" :key="index" class="h-16 animate-pulse rounded-lg bg-af-bg-subtle"></div>
    </div>
    <div v-else-if="pageItems.length" class="mt-4 divide-y divide-af-border-subtle">
      <div v-for="record in pageItems" :key="record.id" class="flex items-center justify-between gap-3 py-3">
        <div class="min-w-0">
          <p class="truncate text-sm font-semibold text-af-text-primary">{{ record.course_title }}</p>
          <p class="mt-1 text-xs text-af-text-muted">{{ record.driver_name }} · Due {{ new Date(`${record.due_date}T00:00:00`).toLocaleDateString() }}</p>
        </div>
        <button
          v-if="record.status !== 'completed'"
          type="button"
          class="shrink-0 rounded-lg border border-af-accent-primary/50 px-3 py-2 text-xs font-semibold text-af-accent-primary disabled:opacity-50"
          :disabled="completingId === record.id"
          @click="emit('complete', record.id)"
        >
          {{ completingId === record.id ? 'Saving…' : 'Mark complete' }}
        </button>
        <span v-else class="shrink-0 rounded-full bg-af-accent-success-soft px-2.5 py-1 text-xs font-semibold text-af-accent-success">Complete</span>
      </div>
      <div v-if="pageCount > 1" class="flex items-center justify-between pt-3 text-xs text-af-text-muted">
        <span>{{ filteredItems.length }} records · Page {{ page }} of {{ pageCount }}</span>
        <span class="flex gap-2">
          <button type="button" class="rounded border border-af-border-subtle px-2 py-1 disabled:opacity-40" :disabled="page === 1" @click="previousPage">Previous</button>
          <button type="button" class="rounded border border-af-border-subtle px-2 py-1 disabled:opacity-40" :disabled="page === pageCount" @click="nextPage">Next</button>
        </span>
      </div>
    </div>
    <p v-else class="mt-5 rounded-lg bg-af-bg-subtle px-4 py-6 text-center text-sm text-af-text-muted">
      {{ records.length ? 'No records match your search.' : 'No training has been assigned yet.' }}
    </p>
  </ComplianceDialog>
</template>
