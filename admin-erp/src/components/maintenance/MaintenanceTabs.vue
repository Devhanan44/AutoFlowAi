<script setup>
defineProps({
  activeTab: { type: String, required: true },
  counts: { type: Object, required: true },
})

defineEmits(['change'])

const tabs = [
  { id: 'active', label: 'Active Work Orders', countKey: 'active' },
  { id: 'schedule', label: 'Preventative Schedule', countKey: 'scheduled' },
  { id: 'history', label: 'Service History & Logs', countKey: 'history' },
  { id: 'inspections', label: 'Inspection Checklists', countKey: 'inspections' },
  { id: 'triggers', label: 'Predictive Maintenance Triggers', countKey: 'triggers' },
]
</script>

<template>
  <nav
    class="flex min-w-0 gap-2 overflow-x-auto border-b border-af-border-subtle pb-1"
    aria-label="Maintenance sections"
  >
    <button
      v-for="tab in tabs"
      :key="tab.id"
      type="button"
      class="relative flex shrink-0 items-center gap-1.5 whitespace-nowrap rounded-full border px-5 py-3 text-xs font-medium backdrop-blur-md transition-all sm:text-[13px]"
      :class="
        activeTab === tab.id
          ? 'border-af-accent-primary/30 bg-af-accent-primary-soft/80 font-semibold text-af-accent-primary shadow-[0_4px_18px_rgba(59,130,246,0.12)]'
          : 'border-transparent bg-af-bg-surface/40 text-af-text-secondary hover:bg-af-bg-surface/75 hover:text-af-text-primary'
      "
      :aria-current="activeTab === tab.id ? 'page' : undefined"
      @click="$emit('change', tab.id)"
    >
      {{ tab.label }}
      <span
        class="text-[11px]"
        :class="activeTab === tab.id ? 'text-af-accent-primary/75' : 'text-af-text-muted'"
      >
        ({{ counts[tab.countKey] }})
      </span>
      <span
        v-if="activeTab === tab.id"
        class="absolute -bottom-[7px] left-0 h-0.5 w-full rounded-full bg-af-accent-primary"
        aria-hidden="true"
      ></span>
    </button>
  </nav>
</template>
