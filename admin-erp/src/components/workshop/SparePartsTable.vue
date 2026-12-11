<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  parts: { type: Array, default: () => [] },
  maintenanceLogs: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
})
const emit = defineEmits(['action'])
const search = ref('')
const category = ref('')
const status = ref('')
const lowOnly = ref(false)
const page = ref(1)
const pageSize = 6
const categories = ['Lubricants', 'Braking', 'Filters', 'Tyres', 'Electrical', 'Other']

function partCategory(part) {
  if (part.category && part.category !== 'Other') return part.category
  const name = `${part.name} ${part.sku}`.toLowerCase()
  if (/oil|lubricant|grease/.test(name)) return 'Lubricants'
  if (/brake|pad|disc/.test(name)) return 'Braking'
  if (/filter/.test(name)) return 'Filters'
  if (/tyre|tire/.test(name)) return 'Tyres'
  if (/spark|battery|electrical|plug/.test(name)) return 'Electrical'
  return 'Other'
}

function partStatus(part) {
  if (Number(part.quantity) <= 0) return 'Out of Stock'
  if (Number(part.quantity) <= Number(part.low_stock_threshold)) return 'Low Stock'
  return 'In Stock'
}

const filteredParts = computed(() => {
  const term = search.value.trim().toLocaleLowerCase()
  return props.parts.filter((part) => {
    const matchesSearch = !term || `${part.name} ${part.sku} ${part.oem || ''}`.toLocaleLowerCase().includes(term)
    const matchesCategory = !category.value || partCategory(part) === category.value
    const matchesStatus = !status.value || partStatus(part) === status.value
    const matchesLow = !lowOnly.value || partStatus(part) !== 'In Stock'
    return matchesSearch && matchesCategory && matchesStatus && matchesLow
  })
})
const pageCount = computed(() => Math.max(1, Math.ceil(filteredParts.value.length / pageSize)))
const visibleParts = computed(() => filteredParts.value.slice((page.value - 1) * pageSize, page.value * pageSize))
const startItem = computed(() => filteredParts.value.length ? ((page.value - 1) * pageSize) + 1 : 0)
const endItem = computed(() => Math.min(page.value * pageSize, filteredParts.value.length))

watch([search, category, status, lowOnly], () => { page.value = 1 })
watch(pageCount, (count) => { if (page.value > count) page.value = count })

function linkedJobs(part) {
  const jobs = props.maintenanceLogs.filter((log) => (log.parts_used || []).some((usage) => String(usage.part_id) === String(part.id)))
  return jobs.length ? `Auto-deduct: AF-${jobs[0].id}` : 'No linked jobs'
}

function price(value) {
  return `PKR ${Number(value || 0).toLocaleString()}`
}
</script>

<template>
  <section class="overflow-hidden rounded-lg border border-af-border-subtle bg-af-bg-card shadow-sm">
    <div class="flex items-center justify-between border-b border-af-border-subtle px-4 py-3">
      <h2 class="text-sm font-semibold text-af-text-primary">Spare Parts Stock</h2>
      <span class="text-[10px] text-af-text-muted">{{ filteredParts.length }} parts</span>
    </div>
    <div class="grid gap-2 border-b border-af-border-subtle bg-af-bg-subtle/70 p-3 print:hidden lg:grid-cols-[minmax(12rem,1fr)_minmax(15rem,1fr)_7rem_auto]">
      <label class="flex h-9 min-w-0 items-center gap-2 rounded-md border border-af-border-strong bg-af-bg-surface px-2.5 text-af-text-muted focus-within:border-af-accent-primary">
        <span aria-hidden="true">⌕</span>
        <input v-model="search" class="min-w-0 flex-1 bg-transparent text-xs text-af-text-primary outline-none placeholder:text-af-text-muted" type="search" placeholder="Search parts, SKU, OEM..." aria-label="Search parts, SKU, OEM" />
      </label>
      <select v-model="category" class="h-9 min-w-0 rounded-md border border-af-border-strong bg-af-bg-surface px-2 text-xs text-af-text-primary" aria-label="Filter by category">
        <option value="">All Categories (Lubricants, Braking, Filters, Tyres, Electrical)</option>
        <option v-for="item in categories" :key="item" :value="item">{{ item }}</option>
      </select>
      <select v-model="status" class="h-9 rounded-md border border-af-border-strong bg-af-bg-surface px-2 text-xs text-af-text-primary" aria-label="Filter by stock status">
        <option value="">All Statuses</option>
        <option>In Stock</option>
        <option>Low Stock</option>
        <option>Out of Stock</option>
      </select>
      <button type="button" class="h-9 rounded-md border px-3 text-xs font-medium transition" :class="lowOnly ? 'border-blue-300 bg-blue-50 text-blue-800' : 'border-af-border-strong bg-af-bg-surface text-af-text-primary hover:bg-af-bg-subtle'" :aria-pressed="lowOnly" @click="lowOnly = !lowOnly">＋ Filter</button>
    </div>
    <div class="overflow-x-auto">
      <table class="w-full min-w-[850px] border-collapse text-left">
        <thead class="bg-af-bg-subtle">
          <tr class="border-b border-af-border-subtle text-[10px] font-medium text-af-text-secondary">
            <th class="px-3 py-2.5">SKU / Part Name</th>
            <th class="px-3 py-2.5">Category</th>
            <th class="px-3 py-2.5">In Stock / Min Threshold</th>
            <th class="px-3 py-2.5">Unit Price</th>
            <th class="px-3 py-2.5">Linked Jobs / Auto-Deduction</th>
            <th class="px-3 py-2.5">Status</th>
            <th class="px-3 py-2.5">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="part in visibleParts" :key="part.id" class="border-b border-af-border-subtle/80 text-[10px] last:border-0 hover:bg-af-bg-subtle/60">
            <td class="px-3 py-2.5">
              <p class="font-medium text-af-text-primary">{{ part.sku }} · {{ part.name }}</p>
            </td>
            <td class="px-3 py-2.5 text-af-text-secondary">{{ partCategory(part) }}</td>
            <td class="px-3 py-2.5 text-af-text-primary">{{ part.quantity }} Units / Min {{ part.low_stock_threshold }}</td>
            <td class="px-3 py-2.5 text-af-text-primary">{{ price(part.unit_cost_pkr) }}</td>
            <td class="px-3 py-2.5 text-af-text-secondary">{{ linkedJobs(part) }}</td>
            <td class="px-3 py-2.5">
              <span class="rounded-full px-2 py-1 text-[9px] font-medium" :class="partStatus(part) === 'In Stock' ? 'bg-emerald-100 text-emerald-800' : partStatus(part) === 'Low Stock' ? 'bg-amber-100 text-amber-900' : 'bg-red-100 text-red-800'">{{ partStatus(part) }}</span>
            </td>
            <td class="whitespace-nowrap px-3 py-2.5 text-[10px]">
              <button type="button" class="text-blue-800 hover:underline" @click="emit('action', { type: 'edit', part })">Edit</button>
              <span class="px-1 text-af-text-muted">·</span>
              <button type="button" class="text-blue-800 hover:underline" @click="emit('action', { type: 'issue', part })">Issue</button>
              <span class="px-1 text-af-text-muted">·</span>
              <button type="button" class="text-blue-800 hover:underline" @click="emit('action', { type: 'restock', part })">Restock</button>
            </td>
          </tr>
          <tr v-if="!visibleParts.length">
            <td colspan="7" class="px-4 py-10 text-center text-xs text-af-text-muted">
              <span v-if="loading">Loading spare parts…</span>
              <span v-else-if="parts.length">No parts match the selected filters.</span>
              <span v-else>No spare parts are registered. Add a part to start tracking stock.</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <footer class="flex flex-wrap items-center justify-between gap-3 border-t border-af-border-subtle px-4 py-3 text-[10px] text-af-text-secondary">
      <span>Showing {{ startItem }}-{{ endItem }} of {{ filteredParts.length }} items</span>
      <div class="flex items-center gap-1" aria-label="Inventory pagination">
        <button type="button" class="grid h-7 w-7 place-items-center rounded text-sm hover:bg-af-bg-subtle disabled:opacity-40" aria-label="Previous page" :disabled="page === 1" @click="page--">‹</button>
        <span class="min-w-7 rounded bg-blue-50 px-2 py-1 text-center font-semibold text-blue-800">{{ page }}</span>
        <span class="px-1">/ {{ pageCount }}</span>
        <button type="button" class="grid h-7 w-7 place-items-center rounded text-sm hover:bg-af-bg-subtle disabled:opacity-40" aria-label="Next page" :disabled="page >= pageCount" @click="page++">›</button>
      </div>
    </footer>
  </section>
</template>
