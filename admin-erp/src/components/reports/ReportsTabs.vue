<script setup>
import { REPORT_TABS } from '@/stores/reportsStore'

defineProps({
  activeTab: { type: String, required: true },
})

defineEmits(['change'])
</script>

<template>
  <nav
    class="flex min-w-0 gap-2 overflow-x-auto border-b border-af-border-subtle pb-1"
    aria-label="Reports and analytics sections"
  >
    <button
      v-for="tab in REPORT_TABS"
      :key="tab.id"
      type="button"
      class="relative shrink-0 rounded-full border px-5 py-3 text-xs font-medium transition-all sm:text-[13px]"
      :class="
        activeTab === tab.id
          ? 'border-af-accent-primary/30 bg-af-accent-primary-soft font-semibold text-af-accent-primary shadow-[0_4px_18px_rgba(59,130,246,0.12)]'
          : 'border-transparent bg-transparent text-af-text-secondary hover:bg-af-bg-surface hover:text-af-text-primary'
      "
      :aria-current="activeTab === tab.id ? 'page' : undefined"
      @click="$emit('change', tab.id)"
    >
      {{ tab.label }}
      <span
        v-if="activeTab === tab.id"
        class="absolute -bottom-[7px] left-0 h-0.5 w-full rounded-full bg-af-accent-primary"
        aria-hidden="true"
      ></span>
    </button>
  </nav>
</template>
