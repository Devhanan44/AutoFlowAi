<script setup>
import { computed, reactive } from 'vue'
import ModalDrawer from '@/components/common/ModalDrawer.vue'
import { DATE_RANGE_OPTIONS } from '@/stores/reportsStore'

const props = defineProps({
  open: { type: Boolean, default: false },
  dateRange: { type: String, default: '30d' },
})

const emit = defineEmits(['update:open', 'export'])

const sectionOptions = [
  { id: 'kpis', label: 'Executive KPI Summary (Booking Value, Tracked Costs, Utilization)' },
  { id: 'revenue', label: 'Booking Value vs. Recorded Costs (selected date range)' },
  { id: 'segments', label: 'Booking Value by Segment (Retail, B2B, Chauffeur)' },
  { id: 'vehicles', label: 'Vehicle Booking Value & Utilization Ledger' },
]

const form = reactive({
  format: 'PDF',
  sections: ['kpis', 'revenue', 'segments', 'vehicles'],
  filename: 'autoflow-fleet-operations-report',
})

const dateRangeLabel = computed(
  () => DATE_RANGE_OPTIONS.find((item) => item.id === props.dateRange)?.label || 'Last 30 Days',
)

function handleExport() {
  if (!form.sections.length) return
  emit('export', {
    format: form.format,
    dateRangeLabel: dateRangeLabel.value,
    sections: [...form.sections],
    filename: form.filename,
  })
  emit('update:open', false)
}
</script>

<template>
  <ModalDrawer
    :open="open"
    title="Export Full Operations Report"
    @update:open="$emit('update:open', $event)"
  >
    <form id="export-full-report-form" class="space-y-5" @submit.prevent="handleExport">
      <div class="rounded-lg border border-af-border-subtle bg-af-bg-subtle px-3.5 py-2.5 text-xs text-af-text-secondary">
        Reporting Window: <strong class="text-af-text-primary">{{ dateRangeLabel }}</strong>
      </div>

      <div>
        <span class="block text-xs font-medium text-af-text-secondary">Export Format</span>
        <div class="mt-2 grid grid-cols-2 gap-2.5">
          <button
            type="button"
            class="flex items-center justify-center gap-2 rounded-lg border px-3 py-2.5 text-xs font-semibold transition"
            :class="
              form.format === 'PDF'
                ? 'border-status-danger bg-af-accent-danger-soft text-status-danger'
                : 'border-af-border-strong bg-af-bg-surface text-af-text-secondary hover:bg-af-bg-subtle'
            "
            @click="form.format = 'PDF'"
          >
            PDF Statement
          </button>
          <button
            type="button"
            class="flex items-center justify-center gap-2 rounded-lg border px-3 py-2.5 text-xs font-semibold transition"
            :class="
              form.format === 'CSV'
                ? 'border-status-success bg-af-accent-success-soft text-status-success'
                : 'border-af-border-strong bg-af-bg-surface text-af-text-secondary hover:bg-af-bg-subtle'
            "
            @click="form.format = 'CSV'"
          >
            CSV Data Sheet
          </button>
        </div>
      </div>

      <div>
        <span class="block text-xs font-medium text-af-text-secondary">Included Report Sections</span>
        <div class="mt-2 space-y-2">
          <label
            v-for="sec in sectionOptions"
            :key="sec.id"
            class="flex cursor-pointer items-start gap-2.5 rounded-lg border border-af-border-subtle bg-af-bg-surface px-3 py-2.5 text-xs text-af-text-primary hover:bg-af-bg-subtle/60"
          >
            <input
              v-model="form.sections"
              type="checkbox"
              :value="sec.id"
              class="mt-0.5 rounded border-af-border-strong text-af-accent-primary focus:ring-af-accent-primary"
            />
            <span>{{ sec.label }}</span>
          </label>
        </div>
      </div>

      <div>
        <label class="block text-xs font-medium text-af-text-secondary" for="export-filename">File Name Prefix</label>
        <input
          id="export-filename"
          v-model="form.filename"
          type="text"
          class="mt-1.5 h-10 w-full rounded-lg border border-af-border-strong bg-af-bg-surface px-3 text-sm text-af-text-primary outline-none focus:border-af-accent-primary"
        />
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
        form="export-full-report-form"
        :disabled="!form.sections.length"
        class="rounded-lg bg-af-accent-primary px-4 py-2 text-xs font-semibold text-af-text-inverse shadow-sm hover:bg-af-accent-primary-strong disabled:opacity-50"
      >
        Download {{ form.format }}
      </button>
    </template>
  </ModalDrawer>
</template>
