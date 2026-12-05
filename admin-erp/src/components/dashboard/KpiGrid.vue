<script setup>
import KpiCard from '@/components/dashboard/KpiCard.vue'

defineProps({
  kpis: { type: Array, required: true },
})
</script>

<template>
  <section class="mb-7 grid grid-cols-1 gap-4 sm:grid-cols-2 2xl:grid-cols-4" aria-label="Fleet summary">
    <KpiCard v-for="kpi in kpis" :key="kpi.label" v-bind="kpi" />
  </section>
</template>
