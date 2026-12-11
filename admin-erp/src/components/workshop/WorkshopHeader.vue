<script setup>
defineEmits(['add-part', 'new-job', 'stock-audit', 'export'])
</script>

<template>
  <header class="flex flex-col justify-between gap-4 xl:flex-row xl:items-center">
    <div>
      <div class="flex flex-wrap items-center gap-3">
        <h1 class="text-xl font-semibold tracking-tight text-af-text-primary sm:text-2xl">Workshop &amp; Inventory Management</h1>
        <span class="inline-flex items-center gap-1.5 rounded-full bg-emerald-100 px-2.5 py-1 text-[11px] font-medium text-emerald-800">
          <span class="h-1.5 w-1.5 animate-pulse rounded-full bg-emerald-600"></span>
          Live Stock Sync
        </span>
      </div>
      <p class="mt-1 text-sm text-af-text-secondary">Track spare parts stock, predictive odometer service alerts, automated job deductions, and workshop rosters.</p>
    </div>
    <div class="flex flex-wrap gap-2">
      <button type="button" class="rounded-md bg-af-accent-primary px-3 py-2 text-xs font-semibold text-white shadow-sm transition hover:bg-blue-700" @click="$emit('add-part')">＋ Add Spare Part</button>
      <button type="button" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-xs font-medium text-af-text-primary hover:bg-af-bg-subtle" @click="$emit('new-job')">↗ New Job Card</button>
      <button type="button" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-xs font-medium text-af-text-primary hover:bg-af-bg-subtle" @click="$emit('stock-audit')">▤ Stock Audit</button>
      <button type="button" class="rounded-md border border-af-border-strong bg-af-bg-surface px-3 py-2 text-xs font-medium text-af-text-primary hover:bg-af-bg-subtle" @click="$emit('export')">⇩ Export PDF</button>
    </div>
  </header>
</template>
