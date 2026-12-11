<script setup>
import { reactive, watch } from 'vue'
import ModalDrawer from '@/components/common/ModalDrawer.vue'

const props = defineProps({
  open: { type: Boolean, default: false },
})

const emit = defineEmits(['update:open', 'submit'])

function todayLocal() {
  const today = new Date()
  const localDate = new Date(today.getTime() - today.getTimezoneOffset() * 60_000)
  return localDate.toISOString().slice(0, 10)
}

const form = reactive({
  title: 'Booking Value & Utilization Summary',
  reportType: 'Booking Value & Utilization',
  frequency: 'Weekly (Mondays, 08:00 PKT)',
  format: 'PDF',
  recipient: '',
  nextRun: todayLocal(),
})

watch(
  () => props.open,
  (isOpen) => {
    if (isOpen) {
      form.title = 'Booking Value & Utilization Summary'
      form.reportType = 'Booking Value & Utilization'
      form.frequency = 'Weekly (Mondays, 08:00 PKT)'
      form.format = 'PDF'
      form.recipient = ''
      form.nextRun = todayLocal()
    }
  },
)

function handleSubmit() {
  if (!form.title.trim() || !form.recipient.trim()) return
  emit('submit', { ...form })
  emit('update:open', false)
}
</script>

<template>
  <ModalDrawer
    :open="open"
    title="Save Report Schedule"
    @update:open="$emit('update:open', $event)"
  >
    <form id="schedule-report-form" class="space-y-4" @submit.prevent="handleSubmit">
      <div>
        <label class="block text-xs font-medium text-af-text-secondary" for="schedule-title">Schedule Name</label>
        <input
          id="schedule-title"
          v-model="form.title"
          type="text"
          required
          class="mt-1.5 h-10 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"
        />
      </div>

      <div>
        <label class="block text-xs font-medium text-af-text-secondary" for="schedule-type">Report Module</label>
        <select
          id="schedule-type"
          v-model="form.reportType"
          class="mt-1.5 h-10 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"
        >
          <option>Booking Value &amp; Utilization</option>
          <option>Booking Value Summary (Tax Rates Not Configured)</option>
          <option>B2B Corporate Booking Value Summary</option>
          <option>M-Tag Highway Toll &amp; Challan Audit</option>
          <option>Workshop Parts &amp; Operating Expense Sheet</option>
        </select>
      </div>

      <div class="grid gap-3 sm:grid-cols-2">
        <div>
          <label class="block text-xs font-medium text-af-text-secondary" for="schedule-frequency">Delivery Cadence</label>
          <select
            id="schedule-frequency"
            v-model="form.frequency"
            class="mt-1.5 h-10 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"
          >
            <option>Daily (08:00 PKT)</option>
            <option>Weekly (Mondays, 08:00 PKT)</option>
            <option>Bi-Weekly</option>
            <option>Monthly (1st of month)</option>
          </select>
        </div>

        <div>
          <label class="block text-xs font-medium text-af-text-secondary" for="schedule-format">Format</label>
          <select
            id="schedule-format"
            v-model="form.format"
            class="mt-1.5 h-10 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"
          >
            <option value="PDF">PDF Document</option>
            <option value="CSV">CSV Spreadsheet</option>
          </select>
        </div>
      </div>

      <div class="grid gap-3 sm:grid-cols-2">
        <div>
          <label class="block text-xs font-medium text-af-text-secondary" for="schedule-recipient">Recipient Email</label>
          <input
            id="schedule-recipient"
            v-model="form.recipient"
            type="email"
            required
            class="mt-1.5 h-10 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"
          />
        </div>

        <div>
          <label class="block text-xs font-medium text-af-text-secondary" for="schedule-next-run">First Delivery Date</label>
          <input
            id="schedule-next-run"
            v-model="form.nextRun"
            type="date"
            required
            class="mt-1.5 h-10 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"
          />
        </div>
      </div>
    </form>

    <template #footer>
      <button
        type="button"
        class="rounded-lg border border-af-border-strong bg-af-bg-surface px-4 py-2 text-xs font-medium text-af-text-secondary hover:bg-af-bg-subtle"
        @click="$emit('update:open', false)"
      >
        Cancel
      </button>
      <button
        type="submit"
        form="schedule-report-form"
        class="rounded-lg bg-af-accent-primary px-4 py-2 text-xs font-semibold text-af-text-inverse shadow-sm hover:bg-af-accent-primary-strong"
      >
        Save Schedule
      </button>
    </template>
  </ModalDrawer>
</template>
