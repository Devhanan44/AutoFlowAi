<script setup>
import { computed, ref, watch } from 'vue'
import StatusBadge from '@/components/common/StatusBadge.vue'

const props = defineProps({
  records: { type: Array, required: true },
  loading: { type: Boolean, default: false },
  labels: { type: Object, required: true },
  selectedId: { type: [String, Number], default: null },
})
const emit = defineEmits(['select', 'view', 'edit', 'inspect', 'delete'])

const page = ref(1)
const pageSize = 20
const pageCount = computed(() => Math.max(1, Math.ceil(props.records.length / pageSize)))
const visiblePages = computed(() => {
  const start = Math.max(1, Math.min(page.value - 2, pageCount.value - 4))
  const end = Math.min(pageCount.value, start + 4)
  return Array.from({ length: end - start + 1 }, (_, index) => start + index)
})
const visibleRecords = computed(() =>
  props.records.slice((page.value - 1) * pageSize, page.value * pageSize),
)
const firstRow = computed(() => (props.records.length ? (page.value - 1) * pageSize + 1 : 0))
const lastRow = computed(() => Math.min(page.value * pageSize, props.records.length))

watch(() => props.records.length, () => {
  page.value = Math.min(page.value, pageCount.value)
})

function goToPage(nextPage) {
  page.value = Math.min(pageCount.value, Math.max(1, nextPage))
}
</script>

<template>
  <section class="min-w-0 overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <header class="flex items-center justify-between border-b border-af-border-subtle px-4 py-3">
      <h2 class="text-sm font-semibold text-af-text-primary">{{ labels.title }}</h2>
      <span class="text-xs text-af-text-muted">{{ records.length }} {{ labels.records }}</span>
    </header>
    <div class="max-h-[390px] overflow-auto">
      <table class="w-full min-w-[1050px] border-collapse text-left">
        <thead class="sticky top-0 z-10 bg-af-bg-subtle">
          <tr class="border-b border-af-border-subtle">
            <th v-for="column in labels.columns" :key="column.key" class="whitespace-nowrap px-2.5 py-2 text-[10px] font-semibold text-af-text-secondary">
              {{ column.label }}
            </th>
            <th class="px-2.5 py-2 text-[10px] font-semibold text-af-text-secondary">{{ labels.actions }}</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="record in visibleRecords"
            :key="record.mapId"
            class="border-b border-af-border-subtle last:border-0 hover:bg-af-bg-subtle"
            :class="String(selectedId) === String(record.mapId) ? 'bg-af-accent-primary-soft/50' : ''"
            @click="emit('select', record)"
          >
            <td class="whitespace-nowrap px-2.5 py-2 text-[10px] font-medium text-af-accent-primary">{{ record.label }}</td>
            <td class="whitespace-nowrap px-2.5 py-2 text-[10px] text-af-text-secondary">{{ record.category }}</td>
            <td class="whitespace-nowrap px-2.5 py-2 text-[10px] text-af-text-primary">{{ record.makeModel }}</td>
            <td class="whitespace-nowrap px-2.5 py-2"><StatusBadge :status="record.statusLabel" /></td>
            <td class="max-w-32 truncate px-2.5 py-2 text-[10px] text-af-text-secondary">{{ record.location || labels.unavailable }}</td>
            <td class="max-w-32 truncate px-2.5 py-2 text-[10px] text-af-text-secondary">{{ record.operator || labels.unavailable }}</td>
            <td class="whitespace-nowrap px-2.5 py-2 text-[10px] tabular-nums text-af-text-secondary">{{ record.lastServiceDate || labels.unavailable }}</td>
            <td class="whitespace-nowrap px-2.5 py-2">
              <span class="rounded-full px-2 py-1 text-[10px] tabular-nums" :class="!record.nextServiceDue ? 'bg-af-bg-subtle text-af-text-muted' : record.dueSoon ? 'bg-af-accent-warning-soft text-af-accent-warning' : 'bg-af-accent-success-soft text-af-accent-success'">
                {{ record.nextServiceDue || labels.unavailable }}
              </span>
            </td>
            <td class="whitespace-nowrap px-2 py-2">
              <div class="flex items-center gap-1">
                <button type="button" class="rounded p-1 text-af-text-secondary hover:bg-af-bg-subtle hover:text-af-accent-primary" :aria-label="`${labels.view} ${record.label}`" @click.stop="emit('view', record)">◉</button>
                <button type="button" class="rounded p-1 text-af-text-secondary hover:bg-af-bg-subtle hover:text-af-accent-primary" :aria-label="`${labels.edit} ${record.label}`" @click.stop="emit('edit', record)">✎</button>
                <button type="button" class="rounded p-1 text-af-text-secondary hover:bg-af-bg-subtle hover:text-af-accent-warning" :aria-label="`${labels.inspect} ${record.label}`" @click.stop="emit('inspect', record)">◷</button>
                <button type="button" class="rounded p-1 text-af-accent-danger hover:bg-af-accent-danger-soft" :aria-label="`${labels.delete} ${record.label}`" @click.stop="emit('delete', record)">×</button>
              </div>
            </td>
          </tr>
          <tr v-if="loading">
            <td :colspan="labels.columns.length + 1" class="px-4 py-10 text-center text-sm text-af-text-muted">{{ labels.loading }}</td>
          </tr>
          <tr v-else-if="!visibleRecords.length">
            <td :colspan="labels.columns.length + 1" class="px-4 py-10 text-center text-sm text-af-text-muted">{{ labels.empty }}</td>
          </tr>
        </tbody>
      </table>
    </div>
    <footer class="flex flex-wrap items-center justify-between gap-3 border-t border-af-border-subtle px-4 py-3 text-xs text-af-text-muted">
      <span>{{ labels.showing }} {{ firstRow }}–{{ lastRow }} {{ labels.of }} {{ records.length }} {{ labels.records }}</span>
      <div class="flex items-center gap-1">
        <button type="button" class="rounded border border-af-border-subtle px-2 py-1 disabled:opacity-40" :disabled="page === 1" :aria-label="labels.previous" @click="goToPage(page - 1)">‹</button>
        <button
          v-for="pageNumber in visiblePages"
          :key="pageNumber"
          type="button"
          class="min-w-7 rounded px-2 py-1"
          :class="page === pageNumber ? 'bg-af-accent-primary-soft text-af-accent-primary' : 'text-af-text-secondary hover:bg-af-bg-subtle'"
          :aria-label="`${labels.page} ${pageNumber}`"
          @click="goToPage(pageNumber)"
        >{{ pageNumber }}</button>
        <button type="button" class="rounded border border-af-border-subtle px-2 py-1 disabled:opacity-40" :disabled="page === pageCount" :aria-label="labels.next" @click="goToPage(page + 1)">›</button>
      </div>
    </footer>
  </section>
</template>
