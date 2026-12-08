<script setup>
defineProps({
  model: { type: Object, required: true },
  copy: { type: Object, required: true },
})
</script>

<template>
  <article class="rounded-xl border border-af-border-subtle bg-af-bg-surface p-5 shadow-sm">
    <h2 class="text-sm font-semibold text-af-text-primary">{{ copy.title }}</h2>
    <div class="mt-4 grid grid-cols-[minmax(92px,0.8fr)_minmax(0,1.2fr)] gap-3">
      <svg viewBox="0 0 120 160" class="h-40 w-full rounded-lg bg-af-bg-subtle" role="img" :aria-label="copy.zonesLabel">
        <path d="M-5 24 L125 58 M-8 76 L128 104 M8 166 L74 -5 M54 166 L118 6 M-4 132 L124 22" fill="none" stroke="var(--af-border-strong)" stroke-width="2" />
        <path d="M0 49 L120 82 M20 160 L92 0" fill="none" stroke="var(--af-bg-surface)" stroke-width="3" />
        <g v-for="zone in model.zones" :key="zone.id">
          <circle :cx="zone.x" :cy="zone.y" :r="8 + (zone.utilization / 20)" fill="var(--af-accent-warning)" fill-opacity="0.7" />
          <circle :cx="zone.x" :cy="zone.y" r="5" fill="var(--af-accent-danger)" />
        </g>
      </svg>
      <div class="min-w-0">
        <p class="text-[10px] text-af-text-muted">{{ copy.mileageLabel }}</p>
        <p class="mt-0.5 text-xl font-semibold tabular-nums text-af-text-primary">{{ Number(model.monthlyKm).toLocaleString() }} <span class="text-xs font-normal text-af-text-muted">{{ copy.distanceUnit }}</span></p>
        <div class="mt-2 border-t border-af-border-subtle pt-2">
          <p class="text-[10px] text-af-text-muted">{{ copy.efficiencyLabel }}</p>
          <p class="mt-0.5 text-xl font-semibold tabular-nums text-af-text-primary">{{ model.efficiency }} <span class="text-xs font-normal text-af-text-muted">{{ copy.fuelEfficiencyUnit }}</span></p>
        </div>
        <p class="mb-1 mt-2 text-[10px] font-medium text-af-text-secondary">{{ copy.zonesLabel }}</p>
        <div class="space-y-1.5">
          <div v-for="zone in model.zones" :key="zone.id" class="min-w-0">
            <div class="flex items-center justify-between gap-2 text-[9px]">
              <span class="truncate text-af-text-secondary">{{ zone.name }}</span>
              <span class="shrink-0 tabular-nums text-af-text-muted">{{ zone.utilization }}%</span>
            </div>
            <div class="mt-0.5 h-1 overflow-hidden rounded-full bg-af-bg-subtle">
              <span class="block h-full rounded-full bg-af-accent-success" :style="{ width: `${Math.min(100, Math.max(0, zone.utilization))}%` }"></span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </article>
</template>
