<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  columns: { type: Array, required: true },
  data: { type: Array, required: true },
  searchable: { type: Boolean, default: true },
  sortable: { type: Boolean, default: true },
  pageSize: { type: Number, default: 8 },
  rowKey: { type: String, default: 'id' },
})

const search = ref('')
const sortKey = ref('')
const sortDirection = ref(1)
const page = ref(1)

const filtered = computed(() => {
  const query = search.value.trim().toLowerCase()
  let rows = props.data.filter((row) => {
    if (!query) return true
    return props.columns.some((column) => {
      const value = column.value ? column.value(row) : row[column.key]
      return String(value ?? '').toLowerCase().includes(query)
    })
  })
  if (props.sortable && sortKey.value) {
    const column = props.columns.find((item) => item.key === sortKey.value)
    rows = [...rows].sort((left, right) => {
      const a = column?.value ? column.value(left) : left[sortKey.value]
      const b = column?.value ? column.value(right) : right[sortKey.value]
      if (a == null || b == null) return 0
      return (typeof a === 'number' && typeof b === 'number'
        ? a - b
        : String(a).localeCompare(String(b), undefined, { numeric: true })) * sortDirection.value
    })
  }
  return rows
})

const pageCount = computed(() => Math.max(1, Math.ceil(filtered.value.length / props.pageSize)))
const visible = computed(() =>
  filtered.value.slice((page.value - 1) * props.pageSize, page.value * props.pageSize),
)

watch([search, pageCount], () => {
  page.value = Math.min(page.value, pageCount.value)
})

function sortBy(column) {
  if (!props.sortable || column.sortable === false) return
  if (sortKey.value === column.key) sortDirection.value *= -1
  else {
    sortKey.value = column.key
    sortDirection.value = 1
  }
}
</script>

<template>
  <div class="overflow-hidden">
    <label v-if="searchable" class="sr-only">
      Search table
      <input v-model="search" type="search" />
    </label>
    <div class="overflow-x-auto">
      <table class="w-full border-collapse text-left">
        <thead>
          <tr class="border-b border-af-border-subtle">
            <th v-for="column in columns" :key="column.key" class="px-3 py-2.5 text-[8px] font-medium text-af-text-muted">
              <button v-if="sortable && column.sortable !== false" type="button" class="flex items-center gap-1" @click="sortBy(column)">
                {{ column.label }}
                <span v-if="sortKey === column.key">{{ sortDirection === 1 ? '↑' : '↓' }}</span>
              </button>
              <span v-else>{{ column.label }}</span>
            </th>
            <th v-if="$slots.actions" class="px-3 py-2.5 text-[8px] font-medium text-af-text-muted">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, rowIndex) in visible" :key="row[rowKey] ?? rowIndex" class="border-b border-af-border-subtle/80 last:border-0">
            <td v-for="column in columns" :key="column.key" class="px-3 py-2.5 text-[9px] text-af-text-primary">
              <slot :name="`cell-${column.key}`" :row="row" :value="column.value ? column.value(row) : row[column.key]">
                {{ column.value ? column.value(row) : (row[column.key] ?? '—') }}
              </slot>
            </td>
            <td v-if="$slots.actions" class="px-3 py-2.5"><slot name="actions" :row="row" /></td>
          </tr>
          <tr v-if="visible.length === 0">
            <td :colspan="columns.length + ($slots.actions ? 1 : 0)" class="px-3 py-8 text-center text-[10px] text-af-text-muted">
              <slot name="empty">No records found</slot>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>
