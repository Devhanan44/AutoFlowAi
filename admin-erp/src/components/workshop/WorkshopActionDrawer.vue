<script setup>
import { computed, reactive, watch } from 'vue'
import ModalDrawer from '@/components/common/ModalDrawer.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  mode: { type: String, default: '' },
  part: { type: Object, default: null },
  parts: { type: Array, default: () => [] },
  staff: { type: Array, default: () => [] },
  vehicles: { type: Array, default: () => [] },
})
const emit = defineEmits(['update:open', 'submit'])
const mechanics = computed(() => props.staff.filter((member) => /mechanic|workshop/i.test(member.role_type)))

const form = reactive({
  name: '',
  sku: '',
  category: 'Other',
  quantity: 0,
  low_stock_threshold: 5,
  unit_cost_pkr: 0,
  reason: '',
  part_id: '',
  staff_id: '',
  vehicle_id: props.vehicles[0]?.id ? String(props.vehicles[0].id) : '',
  description: '',
  mileage_km: '',
  cost_pkr: 0,
  maintenance_status: 'in_workshop',
  used_part_id: '',
  used_quantity: 1,
})

const titles = {
  add: 'Add Spare Part',
  edit: 'Edit Spare Part',
  issue: 'Issue Stock',
  restock: 'Restock Spare Part',
  'new-job': 'New Job Card',
  audit: 'Stock Audit',
  export: 'Export Workshop Report',
}
const title = computed(() => titles[props.mode] || 'Workshop Action')

watch(() => [props.open, props.mode, props.part], () => {
  Object.assign(form, {
    name: props.part?.name || '',
    sku: props.part?.sku || '',
    category: props.part?.category || 'Other',
    quantity: ['edit', 'audit'].includes(props.mode) ? Number(props.part?.quantity || 0) : 1,
    low_stock_threshold: Number(props.part?.low_stock_threshold ?? 5),
    unit_cost_pkr: Number(props.part?.unit_cost_pkr || 0),
    reason: '',
    part_id: props.part?.id ? String(props.part.id) : props.parts[0]?.id ? String(props.parts[0].id) : '',
    staff_id: mechanics.value[0]?.id ? String(mechanics.value[0].id) : '',
    vehicle_id: '',
    description: '',
    mileage_km: '',
    cost_pkr: 0,
    maintenance_status: 'in_workshop',
    used_part_id: '',
    used_quantity: 1,
  })
})

function submit() {
  if (props.mode === 'add' || props.mode === 'edit') {
    emit('submit', {
      mode: props.mode,
      payload: {
        name: form.name.trim(),
        sku: form.sku.trim(),
        category: form.category,
        quantity: Number(form.quantity),
        low_stock_threshold: Number(form.low_stock_threshold),
        unit_cost_pkr: Number(form.unit_cost_pkr),
      },
    })
    return
  }
  if (props.mode === 'issue' || props.mode === 'restock') {
    emit('submit', {
      mode: props.mode,
      payload: { quantity: Number(form.quantity), reason: form.reason.trim() || 'Manual stock issue' },
    })
    return
  }
  if (props.mode === 'audit') {
    emit('submit', { mode: props.mode, payload: { part_id: Number(form.part_id), quantity: Number(form.quantity) } })
    return
  }
  if (props.mode === 'new-job') {
    const partsUsed = form.used_part_id
      ? [{ part_id: Number(form.used_part_id), quantity: Number(form.used_quantity) }]
      : []
    emit('submit', {
      mode: props.mode,
      payload: {
        staff_id: Number(form.staff_id),
        vehicle_id: Number(form.vehicle_id),
        description: form.description.trim(),
        mileage_km: form.mileage_km === '' ? null : Number(form.mileage_km),
        cost_pkr: Number(form.cost_pkr),
        maintenance_status: form.maintenance_status,
        parts_used: partsUsed,
      },
    })
    return
  }
  emit('submit', { mode: props.mode, payload: {} })
}
</script>

<template>
  <ModalDrawer :open="open" :title="title" @update:open="emit('update:open', $event)">
    <form class="grid gap-4" @submit.prevent="submit">
      <template v-if="mode === 'add' || mode === 'edit'">
        <p class="text-xs text-af-text-secondary">Maintain the part master record and current on-hand quantity.</p>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Part name
          <input v-model.trim="form.name" required maxlength="120" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary" />
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">SKU / Part number
          <input v-model.trim="form.sku" required maxlength="48" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm uppercase text-af-text-primary" />
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Category
          <select v-model="form.category" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary">
            <option>Lubricants</option><option>Braking</option><option>Filters</option><option>Tyres</option><option>Electrical</option><option>Other</option>
          </select>
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Quantity in stock
          <input v-model.number="form.quantity" type="number" min="0" required class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary" />
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Minimum stock threshold
          <input v-model.number="form.low_stock_threshold" type="number" min="0" required class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary" />
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Unit price (PKR)
          <input v-model.number="form.unit_cost_pkr" type="number" min="0" step="0.01" required class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary" />
        </label>
      </template>

      <template v-else-if="mode === 'issue' || mode === 'restock'">
        <div class="rounded-md bg-af-bg-subtle p-3 text-xs text-af-text-secondary">
          <p class="font-semibold text-af-text-primary">{{ part?.name }} · {{ part?.sku }}</p>
          <p class="mt-1">Current stock: {{ part?.quantity }} units</p>
        </div>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">{{ mode === 'issue' ? 'Quantity to issue' : 'Quantity to add' }}
          <input v-model.number="form.quantity" type="number" min="1" required class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary" />
        </label>
        <label v-if="mode === 'issue'" class="grid gap-1 text-xs font-medium text-af-text-secondary">Issue reason
          <input v-model.trim="form.reason" maxlength="300" placeholder="e.g. Workshop service request" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary" />
        </label>
      </template>

      <template v-else-if="mode === 'audit'">
        <p class="text-xs text-af-text-secondary">Enter the physically counted quantity. The stock record will be updated to match the audit.</p>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Spare part
          <select v-model="form.part_id" required class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary">
            <option v-for="item in parts" :key="item.id" :value="String(item.id)">{{ item.sku }} · {{ item.name }} ({{ item.quantity }} on hand)</option>
          </select>
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Counted quantity
          <input v-model.number="form.quantity" type="number" min="0" required class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary" />
        </label>
      </template>

      <template v-else-if="mode === 'new-job'">
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Assigned mechanic
          <select v-model="form.staff_id" required class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary">
            <option value="" disabled>Select mechanic</option>
            <option v-for="member in mechanics" :key="member.id" :value="String(member.id)">{{ member.full_name }} · {{ member.role_type }}</option>
          </select>
          <span v-if="!mechanics.length" class="text-[11px] font-normal text-amber-800">Add a mechanic or workshop staff member before creating a job card.</span>
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Vehicle
          <select v-model="form.vehicle_id" required class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary">
            <option value="" disabled>Select vehicle</option>
            <option v-for="vehicle in vehicles" :key="vehicle.id" :value="String(vehicle.id)">{{ vehicle.name }} · {{ vehicle.plate_number }}</option>
          </select>
          <span v-if="!vehicles.length" class="text-[11px] font-normal text-amber-800">Vehicles could not be loaded. Refresh before creating a job card.</span>
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Job details
          <textarea v-model.trim="form.description" required maxlength="2000" rows="3" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary"></textarea>
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Odometer (km)
          <input v-model.number="form.mileage_km" type="number" min="0" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary" />
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Labor/service charge (PKR; excludes listed parts)
          <input v-model.number="form.cost_pkr" type="number" min="0" step="0.01" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary" />
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Part deduction (optional)
          <select v-model="form.used_part_id" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary">
            <option value="">No part allocated</option>
            <option v-for="item in parts" :key="item.id" :value="String(item.id)">{{ item.sku }} · {{ item.name }} ({{ item.quantity }} on hand)</option>
          </select>
        </label>
        <label v-if="form.used_part_id" class="grid gap-1 text-xs font-medium text-af-text-secondary">Part quantity
          <input v-model.number="form.used_quantity" type="number" min="1" required class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary" />
        </label>
        <label class="grid gap-1 text-xs font-medium text-af-text-secondary">Job status
          <select v-model="form.maintenance_status" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary">
            <option value="in_workshop">In workshop</option>
            <option value="completed">Completed</option>
          </select>
        </label>
      </template>

      <template v-else-if="mode === 'export'">
        <p class="text-sm text-af-text-secondary">Open the browser print dialog to save the current workshop inventory view as a PDF.</p>
      </template>

      <footer class="mt-2 flex justify-end gap-2 border-t border-af-border-subtle pt-4">
        <button type="button" class="rounded-md border border-af-border-strong px-3 py-2 text-xs font-medium text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('update:open', false)">Cancel</button>
        <button type="submit" class="rounded-md bg-af-accent-primary px-3 py-2 text-xs font-semibold text-white hover:bg-blue-700" :disabled="mode === 'new-job' && (!mechanics.length || !vehicles.length)">
          {{ mode === 'export' ? 'Print / Save PDF' : mode === 'audit' ? 'Save Audit' : mode === 'issue' ? 'Confirm Issue' : mode === 'restock' ? 'Restock Stock' : mode === 'new-job' ? 'Create Job Card' : 'Save Part' }}
        </button>
      </footer>
    </form>
  </ModalDrawer>
</template>
