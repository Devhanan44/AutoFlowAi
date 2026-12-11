<script setup>
defineProps({
  activeTab: { type: String, required: true },
})
defineEmits(['change'])

const tabs = [
  { id: 'inventory', label: 'Spare Parts Inventory' },
  { id: 'jobs', label: 'Active Maintenance Jobs (18)' },
  { id: 'alerts', label: 'Predictive Alerts & Odometer (8)' },
  { id: 'reorders', label: 'Purchase & Reorder Logs' },
  { id: 'roster', label: 'Mechanic Roster & Duties' },
]
</script>

<template>
  <nav class="flex min-w-0 gap-1 overflow-x-auto border-b border-af-border-subtle" aria-label="Workshop sections">
    <button
      v-for="tab in tabs"
      :key="tab.id"
      type="button"
      class="shrink-0 border-b-2 px-3 py-3 text-xs font-medium transition-colors"
      :class="activeTab === tab.id ? 'border-af-accent-primary text-blue-800' : 'border-transparent text-af-text-secondary hover:border-af-border-strong hover:text-af-text-primary'"
      :aria-current="activeTab === tab.id ? 'page' : undefined"
      @click="$emit('change', tab.id)"
    >{{ tab.label }}</button>
  </nav>
</template>
