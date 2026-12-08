<script setup>
import { computed } from 'vue'

const props = defineProps({ staff: { type: Array, default: () => [] } })
const emit = defineEmits(['add', 'payroll', 'roster'])
const onDuty = computed(() => props.staff.filter((member) => ['on-duty', 'on-trip'].includes(member.status)))
const available = computed(() => props.staff.filter((member) => member.status === 'available' || member.status === 'off-duty'))
const coverage = computed(() => props.staff.length ? Math.round((onDuty.value.length / props.staff.length) * 100) : 0)
</script>

<template>
  <aside class="grid gap-3">
    <section class="rounded-xl border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <h2 class="text-sm font-semibold text-af-text-primary">Quick actions</h2>
      <div class="mt-3 grid gap-2">
        <button type="button" class="rounded-lg bg-af-bg-sidebar px-3 py-2.5 text-xs font-semibold text-af-text-inverse hover:opacity-90" @click="emit('add')">Add new staff</button>
        <button type="button" class="rounded-lg border border-af-border-subtle px-3 py-2.5 text-xs font-medium text-af-text-primary hover:bg-af-bg-subtle" @click="emit('payroll')">Generate payroll report</button>
        <button type="button" class="rounded-lg border border-af-border-subtle px-3 py-2.5 text-xs font-medium text-af-text-primary hover:bg-af-bg-subtle" @click="emit('roster')">View roster</button>
      </div>
      <div class="mt-5 border-t border-af-border-subtle pt-4">
        <h3 class="text-sm font-semibold text-af-text-primary">On duty now</h3>
        <p v-if="!onDuty.length" class="mt-3 text-xs text-af-text-muted">No team members currently on duty.</p>
        <div v-for="member in onDuty.slice(0, 4)" :key="member.id" class="mt-3 flex items-center justify-between gap-2">
          <div class="min-w-0"><p class="truncate text-xs font-medium text-af-text-primary">{{ member.full_name }}</p><p class="text-[10px] capitalize text-af-text-muted">{{ member.role_type }}<span v-if="member.trip_id"> · Trip #{{ member.trip_id }}</span></p></div>
          <span class="h-2 w-2 shrink-0 rounded-full bg-af-accent-success"></span>
        </div>
      </div>
      <div class="mt-4 border-t border-af-border-subtle pt-4">
        <h3 class="text-sm font-semibold text-af-text-primary">Upcoming shifts</h3>
        <p v-if="!available.length" class="mt-3 text-xs text-af-text-muted">No off-duty or available staff.</p>
        <div v-for="member in available.slice(0, 3)" :key="member.id" class="mt-3 flex items-center justify-between gap-2">
          <div class="min-w-0"><p class="truncate text-xs font-medium text-af-text-primary">{{ member.full_name }}</p><p class="text-[10px] text-af-text-muted">{{ member.shift_name }} · {{ member.shift_start }}–{{ member.shift_end }}</p></div>
          <span class="text-[10px] capitalize text-af-text-secondary">{{ member.status.replace('-', ' ') }}</span>
        </div>
      </div>
    </section>
    <section class="rounded-xl border border-af-border-subtle bg-af-bg-card p-4 shadow-sm">
      <div class="flex items-start justify-between"><div><h2 class="text-sm font-semibold text-af-text-primary">Duty coverage</h2><p class="mt-1 text-[11px] text-af-text-muted">Active team on-duty or on-trip</p></div><span class="text-xl font-semibold text-af-text-primary">{{ coverage }}%</span></div>
      <div class="mt-4 h-2 overflow-hidden rounded-full bg-af-bg-subtle"><div class="h-full rounded-full bg-af-accent-primary transition-all" :style="{ width: `${coverage}%` }"></div></div>
      <p class="mt-2 text-[10px] text-af-text-muted">{{ onDuty.length }} of {{ staff.length }} active staff</p>
    </section>
  </aside>
</template>
