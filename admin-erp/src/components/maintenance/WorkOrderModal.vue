<script setup>
import { reactive, watch } from 'vue'
import ModalDrawer from '@/components/common/ModalDrawer.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  order: { type: Object, default: null },
  vehicles: { type: Array, required: true },
  mechanics: { type: Array, required: true },
  saving: { type: Boolean, default: false },
  initialStatus: { type: String, default: 'in_progress' },
})

const emit = defineEmits(['update:open', 'submit'])

const categories = ['Engine', 'Brakes', 'AC', 'Tyres', 'Suspension', 'Electrical', 'Inspection', 'Other']
const form = reactive({
  vehicle_id: '',
  category: 'Engine',
  service_type: '',
  priority: 'medium',
  assigned_mechanic_id: '',
  status: 'in_progress',
  description: '',
  odometer_km: '',
  scheduled_at: '',
  estimated_cost_pkr: '',
  actual_cost_pkr: '',
})

function toLocalDateTime(value) {
  if (!value) return ''
  return String(value).slice(0, 16)
}

function resetForm() {
  const order = props.order
  form.vehicle_id = order ? String(order.vehicle_id) : ''
  form.category = order?.category || 'Engine'
  form.service_type = order?.service_type || ''
  form.priority = order?.priority || 'medium'
  form.assigned_mechanic_id = order?.assigned_mechanic_id ? String(order.assigned_mechanic_id) : ''
  form.status = order?.status || props.initialStatus
  form.description = order?.description || ''
  form.odometer_km = order?.odometer_km ?? ''
  form.scheduled_at = toLocalDateTime(order?.scheduled_at)
  form.estimated_cost_pkr = order?.estimated_cost_pkr ?? ''
  form.actual_cost_pkr = order?.actual_cost_pkr ?? ''
}

watch(
  () => [props.open, props.order, props.initialStatus],
  ([isOpen]) => {
    if (isOpen) resetForm()
  },
  { immediate: true },
)

function submit() {
  const assignedMechanicId = form.assigned_mechanic_id
    ? Number(form.assigned_mechanic_id)
    : null
  if (props.order) {
    const payload = {
      status: form.status,
      priority: form.priority,
      assigned_mechanic_id: assignedMechanicId,
      scheduled_at: form.scheduled_at || null,
      estimated_cost_pkr: form.estimated_cost_pkr === '' ? null : Number(form.estimated_cost_pkr),
    }
    if (form.status === 'completed') {
      payload.actual_cost_pkr = form.actual_cost_pkr === '' ? null : Number(form.actual_cost_pkr)
    }
    emit('submit', payload)
    return
  }

  emit('submit', {
    vehicle_id: Number(form.vehicle_id),
    category: form.category,
    service_type: form.service_type.trim(),
    priority: form.priority,
    assigned_mechanic_id: assignedMechanicId,
    status: form.status,
    description: form.description.trim(),
    odometer_km: form.odometer_km === '' ? null : Number(form.odometer_km),
    scheduled_at: form.scheduled_at || null,
    estimated_cost_pkr: form.estimated_cost_pkr === '' ? null : Number(form.estimated_cost_pkr),
  })
}
</script>

<template>
  <ModalDrawer
    :open="open"
    :title="order ? `Update ${order.work_order_code}` : 'Create Vehicle Work Order'"
    @update:open="emit('update:open', $event)"
  >
    <form id="maintenance-work-order-form" class="grid gap-4" @submit.prevent="submit">
      <template v-if="!order">
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
          Vehicle
          <select
            v-model="form.vehicle_id"
            required
            class="h-10 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"
          >
            <option value="" disabled>Select vehicle</option>
            <option v-for="vehicle in vehicles" :key="vehicle.id" :value="String(vehicle.id)">
              {{ vehicle.brand }} {{ vehicle.name }} · {{ vehicle.plate_number }}
            </option>
          </select>
          <span v-if="!vehicles.length" class="font-normal text-status-warning">No fleet vehicles are available to select.</span>
        </label>

        <div class="grid gap-3 sm:grid-cols-2">
          <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
            Service category
            <select v-model="form.category" class="h-10 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary">
              <option v-for="category in categories" :key="category" :value="category">{{ category }}</option>
            </select>
          </label>
          <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
            Service type
            <input v-model.trim="form.service_type" required maxlength="120" placeholder="e.g. Brake pad replacement" class="h-10 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary" />
          </label>
        </div>

        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
          Work details
          <textarea v-model.trim="form.description" required maxlength="2000" rows="3" class="rounded-lg border border-af-border-strong bg-af-bg-surface px-3 py-2 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"></textarea>
        </label>
      </template>

      <div class="grid gap-3 sm:grid-cols-2">
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
          Priority
          <select v-model="form.priority" class="h-10 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary">
            <option value="low">Low</option>
            <option value="medium">Medium</option>
            <option value="high">High</option>
            <option value="critical">Critical</option>
          </select>
        </label>
        <label v-if="order" class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
          Status
          <select v-model="form.status" class="h-10 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary">
            <option value="scheduled">Scheduled</option>
            <option value="in_progress">In Progress</option>
            <option value="awaiting_parts">Awaiting Parts</option>
            <option value="completed">Completed</option>
            <option value="cancelled">Cancelled</option>
          </select>
        </label>
        <label v-else class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
          Initial status
          <select v-model="form.status" class="h-10 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary">
            <option value="scheduled">Scheduled</option>
            <option value="in_progress">In Progress</option>
            <option value="awaiting_parts">Awaiting Parts</option>
          </select>
        </label>
      </div>

      <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
        Assigned mechanic
        <select v-model="form.assigned_mechanic_id" class="h-10 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary">
          <option value="">Unassigned</option>
          <option v-for="mechanic in mechanics" :key="mechanic.id" :value="String(mechanic.id)">
            {{ mechanic.full_name }} · {{ mechanic.role_type }}
          </option>
        </select>
        <span v-if="!mechanics.length" class="font-normal text-af-text-muted">No active mechanics or workshop staff are recorded.</span>
      </label>

      <div class="grid gap-3 sm:grid-cols-2">
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
          Odometer (km)
          <input v-if="!order" v-model.number="form.odometer_km" type="number" min="0" class="h-10 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary" />
          <span v-else class="h-10 rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3 py-2.5 text-sm text-af-text-secondary">
            {{ form.odometer_km === '' ? 'Not recorded' : `${Number(form.odometer_km).toLocaleString()} km` }}
          </span>
        </label>
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
          Scheduled date &amp; time
          <input v-model="form.scheduled_at" type="datetime-local" :required="form.status === 'scheduled'" class="h-10 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary" />
        </label>
      </div>

      <div class="grid gap-3 sm:grid-cols-2">
        <label class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
          Estimated cost (PKR)
          <input v-model="form.estimated_cost_pkr" type="number" min="0" step="0.01" class="h-10 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary" />
        </label>
        <label v-if="order" class="grid gap-1.5 text-xs font-medium text-af-text-secondary">
          Actual cost (PKR)
          <input v-model="form.actual_cost_pkr" type="number" min="0" step="0.01" :disabled="form.status !== 'completed'" class="h-10 rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary disabled:cursor-not-allowed disabled:opacity-50" />
        </label>
      </div>
      <p v-if="!order" class="rounded-lg bg-af-bg-subtle p-3 text-[11px] leading-5 text-af-text-muted">
        Estimated costs are planning values. Expenses are reported only after an actual cost is recorded on a completed work order.
      </p>
    </form>

    <template #footer>
      <button
        type="button"
        class="rounded-lg border border-af-border-strong bg-af-bg-surface px-4 py-2 text-xs font-medium text-af-text-secondary transition hover:bg-af-bg-subtle"
        :disabled="saving"
        @click="emit('update:open', false)"
      >
        Cancel
      </button>
      <button
        type="submit"
        form="maintenance-work-order-form"
        class="rounded-lg bg-af-accent-primary px-4 py-2 text-xs font-semibold text-af-text-inverse transition hover:bg-af-accent-primary-strong disabled:opacity-50"
        :disabled="saving || (!order && !vehicles.length)"
      >
        {{ saving ? 'Saving...' : order ? 'Save Work Order' : 'Create Work Order' }}
      </button>
    </template>
  </ModalDrawer>
</template>
