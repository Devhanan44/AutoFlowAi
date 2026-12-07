<script setup>
defineProps({
  alert: { type: Object, required: true },
  busy: { type: Boolean, default: false },
})
const emit = defineEmits(['acknowledge', 'inspect'])

function alertTime(value) {
  if (!value) return 'Just now'
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? String(value) : date.toLocaleString([], { hour: 'numeric', minute: '2-digit' })
}
</script>

<template>
  <article class="rounded-lg border border-af-border-subtle border-l-4 bg-af-bg-card p-3 shadow-sm" :class="alert.severity === 'critical' ? 'border-l-af-accent-danger' : 'border-l-af-accent-warning'">
    <div class="flex items-start justify-between gap-2">
      <div class="min-w-0">
        <p class="text-sm font-semibold text-af-text-primary">
          <span class="mr-1 font-bold uppercase" :class="alert.severity === 'critical' ? 'text-af-accent-danger' : 'text-af-accent-warning'">{{ alert.severity || 'Alert' }}:</span>
          {{ alert.title || alert.type || 'Geofence event' }}
        </p>
        <p class="mt-1 text-xs leading-5 text-af-text-secondary">{{ alert.message || alert.description || 'Review this geofence event.' }}</p>
        <time class="mt-1 block text-[11px] text-af-text-muted" :datetime="alert.created_at">{{ alertTime(alert.created_at || alert.timestamp) }}</time>
      </div>
      <span v-if="alert.status === 'acknowledged'" class="shrink-0 rounded-full bg-af-bg-subtle px-2 py-1 text-[10px] font-medium text-af-text-muted">Acknowledged</span>
    </div>
    <div class="mt-3 grid grid-cols-2 gap-2">
      <button
        type="button"
        class="rounded-md border border-af-border-strong px-2 py-1.5 text-xs font-medium text-af-text-primary hover:bg-af-bg-subtle disabled:cursor-not-allowed disabled:opacity-50"
        :disabled="alert.status === 'acknowledged' || busy"
        @click="emit('acknowledge', alert)"
      >{{ busy ? 'Saving…' : alert.status === 'acknowledged' ? 'Acknowledged' : 'Acknowledge' }}</button>
      <button type="button" class="rounded-md border border-af-border-strong px-2 py-1.5 text-xs font-medium text-af-text-primary hover:bg-af-bg-subtle" @click="emit('inspect', alert)">Inspect</button>
    </div>
  </article>
</template>
