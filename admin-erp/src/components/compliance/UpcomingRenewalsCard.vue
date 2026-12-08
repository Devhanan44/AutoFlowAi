<script setup>
import { usePagedSearch } from '@/composables/usePagedSearch'

const props = defineProps({
  renewals: { type: Array, default: () => [] },
})
const emit = defineEmits(['schedule', 'view', 'add'])
const { query, page, pageCount, filteredItems, pageItems, previousPage, nextPage } = usePagedSearch(
  () => props.renewals,
  (item) => `${item.title} ${item.entity_label} ${item.category} ${item.status}`,
  4,
)

function dueLabel(item) {
  if (item.status === 'completed') return 'Completed'
  if (item.status === 'scheduled') return `Scheduled ${formatDate(item.scheduled_for)}`
  if (item.days_until_due < 0) return `${Math.abs(item.days_until_due)} days overdue`
  if (item.days_until_due === 0) return 'Due today'
  return `Due in ${item.days_until_due} days`
}

function formatDate(value) {
  if (!value) return ''
  return new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric', year: 'numeric' }).format(new Date(`${value}T00:00:00`))
}
</script>

<template>
  <article class="flex min-h-[310px] flex-col rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-sm">
    <div class="flex flex-wrap items-center justify-between gap-3">
      <h2 class="text-base font-semibold text-af-text-primary">Upcoming Inspections &amp; Renewals</h2>
      <button type="button" class="text-sm font-semibold text-af-accent-primary hover:underline" @click="emit('add')">
        Add renewal
      </button>
    </div>
    <label class="mt-3 flex h-9 items-center gap-2 rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 text-af-text-muted focus-within:border-af-accent-primary">
      <span aria-hidden="true">⌕</span>
      <input v-model="query" type="search" class="w-full bg-transparent text-sm text-af-text-primary outline-none placeholder:text-af-text-muted" placeholder="Search renewals" aria-label="Search renewals" />
    </label>
    <div v-if="pageItems.length" class="mt-2 flex-1 divide-y divide-af-border-subtle">
      <div v-for="item in pageItems" :key="item.id" class="flex items-center gap-3 py-2.5">
        <button type="button" class="min-w-0 flex-1 text-left" @click="emit('view', item)">
          <span class="block truncate text-sm font-medium text-af-text-primary">{{ item.entity_label }} · {{ item.title }}</span>
          <span class="mt-0.5 block text-xs" :class="item.status === 'overdue' ? 'text-af-accent-danger' : 'text-af-text-muted'">
            {{ dueLabel(item) }}
            <template v-if="item.status !== 'completed'"> · Due {{ formatDate(item.due_date) }}</template>
          </span>
        </button>
        <button
          v-if="item.status !== 'completed'"
          type="button"
          class="min-h-9 shrink-0 rounded-lg border border-af-accent-primary/50 px-3 text-sm font-medium text-af-accent-primary hover:bg-af-accent-primary-soft"
          @click="emit('schedule', item)"
        >
          {{ item.status === 'scheduled' ? 'Reschedule' : 'Schedule' }}
        </button>
        <span v-else class="rounded-full bg-af-accent-success-soft px-2 py-1 text-xs font-medium text-af-accent-success">Done</span>
      </div>
    </div>
    <p v-else class="grid flex-1 place-items-center py-6 text-center text-sm text-af-text-muted">
      {{ filteredItems.length ? 'No renewals match your search.' : 'No renewal records yet. Add one to start tracking due dates.' }}
    </p>
    <div v-if="pageCount > 1" class="mt-2 flex items-center justify-between border-t border-af-border-subtle pt-2 text-xs text-af-text-muted">
      <span>{{ filteredItems.length }} records · Page {{ page }} of {{ pageCount }}</span>
      <span class="flex gap-2">
        <button type="button" class="rounded border border-af-border-subtle px-2 py-1 disabled:opacity-40" :disabled="page === 1" @click="previousPage">Previous</button>
        <button type="button" class="rounded border border-af-border-subtle px-2 py-1 disabled:opacity-40" :disabled="page === pageCount" @click="nextPage">Next</button>
      </span>
    </div>
  </article>
</template>
