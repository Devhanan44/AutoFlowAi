<script setup>
const props = defineProps({
  courses: { type: Array, default: () => [] },
})
const emit = defineEmits(['view-records', 'assign'])
const circumference = 2 * Math.PI * 31

function offset(course) {
  return circumference * (1 - Math.min(100, Math.max(0, course.completion_percent)) / 100)
}
</script>

<template>
  <article class="rounded-xl border border-af-border-subtle bg-af-bg-card p-5 shadow-sm">
    <h2 class="text-base font-semibold text-af-text-primary">Training &amp; Certification Status</h2>
    <div class="mt-5 grid grid-cols-2 gap-y-5 sm:grid-cols-4 sm:gap-2">
      <div v-for="course in courses" :key="course.key" class="flex min-w-0 flex-col items-center text-center">
        <p class="mb-2 min-h-8 text-xs font-medium text-af-text-secondary sm:text-sm">{{ course.title }}</p>
        <div class="relative h-20 w-20">
          <svg viewBox="0 0 80 80" class="h-full w-full -rotate-90" role="img" :aria-label="`${course.title}: ${course.completion_percent}% complete`">
            <circle cx="40" cy="40" r="31" fill="none" stroke="var(--af-bg-subtle)" stroke-width="6" />
            <circle
              cx="40"
              cy="40"
              r="31"
              fill="none"
              stroke="var(--af-accent-success)"
              stroke-width="6"
              stroke-linecap="round"
              :stroke-dasharray="circumference"
              :stroke-dashoffset="offset(course)"
            />
          </svg>
          <span class="absolute inset-0 grid place-items-center text-base font-semibold tabular-nums text-af-text-primary">{{ course.completion_percent }}%</span>
        </div>
        <p class="mt-2 text-xs text-af-text-muted">
          {{ course.assigned_count ? `${course.completed_count}/${course.assigned_count} complete` : 'No assignments' }}
        </p>
      </div>
    </div>
    <div class="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-af-border-subtle pt-4">
      <button
        type="button"
        class="min-h-10 rounded-lg border border-af-accent-primary/50 px-4 text-sm font-semibold text-af-accent-primary hover:bg-af-accent-primary-soft"
        @click="emit('view-records')"
      >
        View Training Records
      </button>
      <button
        type="button"
        class="min-h-10 rounded-lg bg-af-accent-primary px-4 text-sm font-semibold text-af-text-inverse transition hover:opacity-90"
        @click="emit('assign')"
      >
        Assign Training
      </button>
    </div>
  </article>
</template>
