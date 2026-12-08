<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  staff: { type: Array, default: () => [] },
  vehicles: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
  busyId: { type: [Number, String], default: null },
})
const emit = defineEmits(['edit', 'shift', 'inspection', 'payroll', 'deactivate'])
const search = ref('')
const roleFilter = ref('all')
const statusFilter = ref('all')
const page = ref(1)
const pageSize = 8
const roleOptions = ['driver', 'mechanic', 'dispatcher', 'workshop']
const statusOptions = ['on-duty', 'off-duty', 'on-trip', 'in-workshop', 'on-leave', 'available']

const filteredStaff = computed(() => {
  const query = search.value.trim().toLowerCase()
  return props.staff.filter((member) => {
    const matchesQuery = !query || [member.full_name, member.employee_no, member.email, member.role_type]
      .some((value) => String(value || '').toLowerCase().includes(query))
    return matchesQuery
      && (roleFilter.value === 'all' || member.role_type === roleFilter.value)
      && (statusFilter.value === 'all' || member.status === statusFilter.value)
  })
})
const pageCount = computed(() => Math.max(1, Math.ceil(filteredStaff.value.length / pageSize)))
const visibleStaff = computed(() => filteredStaff.value.slice((page.value - 1) * pageSize, page.value * pageSize))

watch([search, roleFilter, statusFilter], () => { page.value = 1 })
watch(pageCount, (count) => { if (page.value > count) page.value = count })

function vehicleLabel(id) {
  const vehicle = props.vehicles.find((item) => String(item.id) === String(id))
  return vehicle ? `${vehicle.name} · ${vehicle.plate_number}` : id ? `Vehicle #${id}` : 'Unassigned'
}

function statusStyle(status) {
  if (['on-duty', 'on-trip', 'available'].includes(status)) return 'bg-af-accent-success-soft text-af-accent-success'
  if (status === 'in-workshop' || status === 'on-leave') return 'bg-af-accent-warning-soft text-af-accent-warning'
  return 'bg-af-bg-subtle text-af-text-muted'
}
</script>

<template>
  <section id="staff-roster" class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <header class="flex flex-col gap-3 border-b border-af-border-subtle px-4 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-5">
      <div><h2 class="text-base font-semibold text-af-text-primary">Staff roster</h2><p class="mt-1 text-xs text-af-text-muted">{{ filteredStaff.length }} active staff members</p></div>
      <div class="flex flex-wrap gap-2">
        <label class="flex h-9 min-w-48 items-center gap-2 rounded-lg border border-af-border-subtle px-2.5">
          <span class="text-af-text-muted">⌕</span>
          <input v-model="search" class="w-full bg-transparent text-xs outline-none placeholder:text-af-text-muted" type="search" aria-label="Search staff directory" placeholder="Search name or employee ID" />
        </label>
        <select v-model="roleFilter" class="h-9 rounded-lg border border-af-border-subtle bg-af-bg-card px-2.5 text-xs text-af-text-primary" aria-label="Filter by staff role">
          <option value="all">All roles</option><option v-for="role in roleOptions" :key="role" :value="role">{{ role }}</option>
        </select>
        <select v-model="statusFilter" class="h-9 rounded-lg border border-af-border-subtle bg-af-bg-card px-2.5 text-xs text-af-text-primary" aria-label="Filter by duty status">
          <option value="all">All statuses</option><option v-for="status in statusOptions" :key="status" :value="status">{{ status.replace('-', ' ') }}</option>
        </select>
      </div>
    </header>
    <div class="overflow-x-auto">
      <table class="w-full min-w-[980px] border-collapse text-left text-sm">
        <thead class="bg-af-bg-subtle text-xs font-semibold text-af-text-secondary"><tr>
          <th class="px-4 py-3">Staff name</th><th class="px-3 py-3">Role</th><th class="px-3 py-3">Status</th><th class="px-3 py-3">Shift</th><th class="px-3 py-3">Vehicle / trip</th><th class="px-4 py-3 text-right">Actions</th>
        </tr></thead>
        <tbody class="divide-y divide-af-border-subtle">
          <tr v-for="member in visibleStaff" :key="member.id" class="hover:bg-af-bg-subtle/60">
            <td class="px-4 py-3">
              <p class="font-medium text-af-text-primary">{{ member.full_name }}</p>
              <p class="mt-0.5 text-[11px] text-af-text-muted">{{ member.employee_no }}<span v-if="member.phone"> · {{ member.phone }}</span></p>
            </td>
            <td class="px-3 py-3 capitalize text-af-text-secondary">{{ member.role_type }}</td>
            <td class="px-3 py-3"><span class="rounded-full px-2 py-1 text-[10px] font-semibold capitalize" :class="statusStyle(member.status)">{{ member.status.replaceAll('-', ' ') }}</span></td>
            <td class="px-3 py-3 text-xs text-af-text-secondary">{{ member.shift_name }}<span class="block text-[10px] text-af-text-muted">{{ member.shift_start }}–{{ member.shift_end }}</span></td>
            <td class="px-3 py-3 text-xs text-af-text-secondary">{{ vehicleLabel(member.vehicle_id) }}<span v-if="member.trip_id" class="block text-[10px] text-af-text-muted">Trip #{{ member.trip_id }}</span></td>
            <td class="px-4 py-3">
              <div class="flex justify-end gap-1">
                <button type="button" class="rounded-md px-2 py-1 text-[11px] font-medium text-af-accent-primary hover:bg-af-accent-primary-soft" @click="emit('edit', member)">Edit</button>
                <button type="button" class="rounded-md px-2 py-1 text-[11px] font-medium text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('shift', member)">Duty</button>
                <button type="button" class="rounded-md px-2 py-1 text-[11px] font-medium text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('inspection', member)">Inspect</button>
                <button type="button" class="rounded-md px-2 py-1 text-[11px] font-medium text-af-text-secondary hover:bg-af-bg-subtle" @click="emit('payroll', member)">Payroll</button>
                <button type="button" class="rounded-md px-2 py-1 text-[11px] font-medium text-af-accent-danger hover:bg-af-accent-danger-soft disabled:opacity-50" :disabled="String(busyId) === String(member.id)" @click="emit('deactivate', member)">{{ busyId === member.id ? 'Saving…' : 'Deactivate' }}</button>
              </div>
            </td>
          </tr>
          <tr v-if="!visibleStaff.length"><td colspan="6" class="px-4 py-12 text-center text-sm text-af-text-muted">{{ loading ? 'Loading staff directory…' : search || roleFilter !== 'all' || statusFilter !== 'all' ? 'No staff match these filters.' : 'No staff members have been added yet.' }}</td></tr>
        </tbody>
      </table>
    </div>
    <footer class="flex items-center justify-between border-t border-af-border-subtle px-4 py-3 text-xs text-af-text-muted sm:px-5">
      <span>{{ filteredStaff.length ? `${(page - 1) * pageSize + 1}–${Math.min(page * pageSize, filteredStaff.length)} of ${filteredStaff.length}` : '0 staff members' }}</span>
      <div class="flex items-center gap-2"><button type="button" class="grid h-8 w-8 place-items-center rounded-md border border-af-border-subtle disabled:opacity-40" aria-label="Previous page" :disabled="page <= 1" @click="page--">‹</button><span>Page {{ page }} of {{ pageCount }}</span><button type="button" class="grid h-8 w-8 place-items-center rounded-md border border-af-border-subtle disabled:opacity-40" aria-label="Next page" :disabled="page >= pageCount" @click="page++">›</button></div>
    </footer>
  </section>
</template>
