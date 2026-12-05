<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  columns: { type: Array, required: true },
  rows: { type: Array, required: true },
  rowKey: { type: String, default: 'id' },
  pageSize: { type: Number, default: 8 },
  searchable: { type: Boolean, default: true },
})

const search = ref('')
const sortKey = ref('')
const sortDirection = ref(1)
const page = ref(1)

const filteredRows = computed(() => {
  const query = search.value.trim().toLocaleLowerCase()
  const matches = props.rows.filter((row) => {
    if (!query) return true
    return props.columns
      .map((column) => column.value?.(row) ?? row[column.key])
      .some((value) => String(value ?? '').toLocaleLowerCase().includes(query))
  })
  if (!sortKey.value) return matches
  return [...matches].sort((left, right) => {
    const a = left[sortKey.value]
    const b = right[sortKey.value]
    if (a == null || b == null) return 0
    const comparison =
      typeof a === 'number' && typeof b === 'number'
        ? a - b
        : String(a).localeCompare(String(b), undefined, { numeric: true })
    return comparison * sortDirection.value
  })
})

const pageCount = computed(() => Math.max(1, Math.ceil(filteredRows.value.length / props.pageSize)))
const visibleRows = computed(() =>
  filteredRows.value.slice((page.value - 1) * props.pageSize, page.value * props.pageSize),
)

watch([search, pageCount], () => {
  page.value = Math.min(page.value, pageCount.value)
})

function sortBy(column) {
  if (!column.sortable) return
  if (sortKey.value === column.key) sortDirection.value *= -1
  else {
    sortKey.value = column.key
    sortDirection.value = 1
  }
}
</script>

<template>
  <section class="table-panel">
    <div v-if="searchable" class="table-toolbar">
      <label class="search-label">
        <span class="visually-hidden">Search table</span>
        <input v-model="search" type="search" placeholder="Search records..." />
      </label>
      <span class="result-count">{{ filteredRows.length }} records</span>
    </div>
    <div class="table-scroll">
      <table>
        <thead>
          <tr>
            <th v-for="column in columns" :key="column.key" scope="col">
              <button
                v-if="column.sortable"
                class="sort-button"
                type="button"
                @click="sortBy(column)"
              >
                {{ column.label }}
                <span v-if="sortKey === column.key">{{ sortDirection === 1 ? '↑' : '↓' }}</span>
              </button>
              <span v-else>{{ column.label }}</span>
            </th>
            <th v-if="$slots.actions" scope="col">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, index) in visibleRows" :key="row[rowKey] ?? index">
            <td v-for="column in columns" :key="column.key">
              <slot :name="`cell-${column.key}`" :row="row" :value="column.value?.(row) ?? row[column.key]">
                {{ column.format ? column.format(row[column.key], row) : (column.value?.(row) ?? row[column.key] ?? '—') }}
              </slot>
            </td>
            <td v-if="$slots.actions"><slot name="actions" :row="row" /></td>
          </tr>
          <tr v-if="visibleRows.length === 0">
            <td class="empty-state" :colspan="columns.length + ($slots.actions ? 1 : 0)">
              <slot name="empty">No records found.</slot>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <footer class="table-footer">
      <span>Page {{ page }} of {{ pageCount }}</span>
      <div>
        <button type="button" :disabled="page <= 1" @click="page -= 1">Previous</button>
        <button type="button" :disabled="page >= pageCount" @click="page += 1">Next</button>
      </div>
    </footer>
  </section>
</template>

<style scoped>
.table-panel {
  overflow: hidden;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  background: var(--bg-surface);
}

.table-toolbar,
.table-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: 0.9rem 1rem;
}

.table-toolbar {
  border-bottom: 1px solid var(--border-subtle);
}

.search-label input {
  width: min(22rem, 60vw);
  padding: 0.65rem 0.8rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-app);
  color: var(--text-primary);
}

.result-count,
.table-footer {
  color: var(--text-muted);
  font-size: 0.8rem;
}

.table-scroll {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  text-align: left;
  white-space: nowrap;
}

th,
td {
  padding: 0.9rem 1rem;
  border-bottom: 1px solid var(--border-subtle);
}

th {
  color: var(--text-muted);
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

td {
  font-size: 0.88rem;
}

tr:last-child td {
  border-bottom: 0;
}

.sort-button {
  padding: 0;
  border: 0;
  background: none;
  color: inherit;
  font: inherit;
  letter-spacing: inherit;
  text-transform: inherit;
}

.empty-state {
  padding: 2rem;
  color: var(--text-muted);
  text-align: center;
}

.table-footer button {
  margin-left: 0.4rem;
  padding: 0.45rem 0.65rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-raised);
  color: var(--text-primary);
}

.visually-hidden {
  position: absolute;
  overflow: hidden;
  width: 1px;
  height: 1px;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
}
</style>
