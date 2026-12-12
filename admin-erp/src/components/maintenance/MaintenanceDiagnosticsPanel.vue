<script setup>
defineProps({
  activeTab: { type: String, required: true },
  inspections: { type: Array, required: true },
  vehicles: { type: Array, required: true },
  serviceDueVehicles: { type: Array, required: true },
  staff: { type: Array, required: true },
})

function findVehicle(id) {
  const vehicle = vehicles.find((row) => row.id === id)
  return vehicle ? `${vehicle.brand} ${vehicle.name} · ${vehicle.plate_number}` : `Vehicle #${id}`
}

function findStaff(id) {
  return staff.find((member) => member.id === id)?.full_name || `Staff #${id}`
}

function formatDateTime(value) {
  if (!value) return 'Not recorded'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? 'Not recorded' : date.toLocaleString()
}

function formatDate(value) {
  if (!value) return 'Not recorded'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? 'Not recorded' : date.toLocaleDateString()
}

function isOverdue(value) {
  if (!value) return false
  const due = new Date(value)
  const today = new Date()
  due.setHours(0, 0, 0, 0)
  today.setHours(0, 0, 0, 0)
  return due < today
}
</script>

<template>
  <section v-if="activeTab === 'inspections'" class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <div class="border-b border-af-border-subtle px-4 py-3.5">
      <h2 class="text-sm font-semibold text-af-text-primary">Vehicle Inspection Checklists</h2>
      <p class="mt-1 text-[11px] text-af-text-muted">Inspection records from the existing staff and vehicle inspection API.</p>
    </div>
    <div class="overflow-x-auto">
      <table class="w-full min-w-[780px] border-collapse text-left">
        <thead class="bg-af-bg-subtle/80 text-[11px] font-medium text-af-text-secondary">
          <tr class="border-b border-af-border-subtle">
            <th class="px-4 py-3">Inspection</th>
            <th class="px-3 py-3">Vehicle</th>
            <th class="px-3 py-3">Completed By</th>
            <th class="px-3 py-3">Odometer</th>
            <th class="px-3 py-3">Fuel</th>
            <th class="px-4 py-3">Recorded</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="inspection in inspections" :key="inspection.id" class="border-b border-af-border-subtle text-xs last:border-0">
            <td class="px-4 py-3 font-medium capitalize text-af-text-primary">{{ inspection.inspection_type }}</td>
            <td class="px-3 py-3 text-af-text-secondary">{{ findVehicle(inspection.vehicle_id) }}</td>
            <td class="px-3 py-3 text-af-text-secondary">{{ findStaff(inspection.staff_id) }}</td>
            <td class="px-3 py-3 tabular-nums text-af-text-secondary">{{ Number(inspection.odometer_km).toLocaleString() }} km</td>
            <td class="px-3 py-3 tabular-nums text-af-text-secondary">{{ inspection.fuel_percent }}%</td>
            <td class="px-4 py-3 text-af-text-secondary">{{ formatDateTime(inspection.created_at) }}</td>
          </tr>
          <tr v-if="!inspections.length">
            <td colspan="6" class="px-4 py-10 text-center text-xs text-af-text-muted">No vehicle inspections have been recorded.</td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>

  <section v-else-if="activeTab === 'triggers'" class="overflow-hidden rounded-xl border border-af-border-subtle bg-af-bg-card shadow-sm">
    <div class="border-b border-af-border-subtle px-4 py-3.5">
      <h2 class="text-sm font-semibold text-af-text-primary">Recorded Service Due Dates</h2>
      <p class="mt-1 text-[11px] text-af-text-muted">Showing vehicle service dates due now or within the next 30 days.</p>
    </div>
    <div class="overflow-x-auto">
      <table class="w-full min-w-[640px] border-collapse text-left">
        <thead class="bg-af-bg-subtle/80 text-[11px] font-medium text-af-text-secondary">
          <tr class="border-b border-af-border-subtle">
            <th class="px-4 py-3">Vehicle</th>
            <th class="px-3 py-3">Current Odometer</th>
            <th class="px-3 py-3">Recorded Last Service</th>
            <th class="px-3 py-3">Next Service Due</th>
            <th class="px-4 py-3">Alert</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="vehicle in serviceDueVehicles" :key="vehicle.id" class="border-b border-af-border-subtle text-xs last:border-0">
            <td class="px-4 py-3 font-medium text-af-text-primary">{{ vehicle.brand }} {{ vehicle.name }} · {{ vehicle.plate_number }}</td>
            <td class="px-3 py-3 tabular-nums text-af-text-secondary">{{ Number(vehicle.current_mileage || 0).toLocaleString() }} km</td>
            <td class="px-3 py-3 text-af-text-secondary">{{ formatDate(vehicle.last_service_date) }}</td>
            <td class="px-3 py-3 text-af-text-secondary">{{ formatDate(vehicle.next_service_due) }}</td>
            <td class="px-4 py-3">
              <span
                class="rounded-full px-2 py-1 text-[10px] font-semibold"
                :class="isOverdue(vehicle.next_service_due) ? 'bg-af-accent-danger-soft text-status-danger' : 'bg-af-accent-warning-soft text-status-warning'"
              >
                {{ isOverdue(vehicle.next_service_due) ? 'Overdue' : 'Due soon' }}
              </span>
            </td>
          </tr>
          <tr v-if="!serviceDueVehicles.length">
            <td colspan="5" class="px-4 py-10 text-center text-xs text-af-text-muted">
              No next-service dates are recorded. Odometer interval thresholds are not configured, so odometer-based predictions are unavailable.
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>
