<script setup>
import StatusBadge from '@/components/common/StatusBadge.vue'

defineProps({ record: { type: Object, required: true } })
const emit = defineEmits(['approve', 'blacklist'])
</script>

<template>
  <article class="review-card">
    <header>
      <div>
        <h2>{{ record.full_name || record.user?.full_name || 'Identity review' }}</h2>
        <p>{{ record.cnic_number || 'CNIC not extracted' }}</p>
      </div>
      <StatusBadge :status="record.is_verified ? 'verified' : 'pending'" />
    </header>
    <dl>
      <div><dt>License number</dt><dd>{{ record.license_number || '—' }}</dd></div>
      <div><dt>License expiry</dt><dd>{{ record.license_expiry || '—' }}</dd></div>
      <div><dt>OCR result</dt><dd>{{ record.failure_reason || (record.is_valid ? 'Fields verified' : 'Needs review') }}</dd></div>
    </dl>
    <footer>
      <button type="button" class="approve" :disabled="record.is_verified" @click="emit('approve', record)">
        Mark verified
      </button>
      <button type="button" class="danger" @click="emit('blacklist', record)">Blacklist user</button>
    </footer>
  </article>
</template>

<style scoped>
.review-card {
  display: grid;
  gap: 1rem;
  padding: 1.2rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  background: var(--bg-surface);
}

header,
footer {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.8rem;
}

h2,
p {
  margin: 0;
}

p,
dt {
  color: var(--text-muted);
  font-size: 0.8rem;
}

dl {
  display: grid;
  gap: 0.65rem;
  margin: 0;
}

dl div {
  display: flex;
  justify-content: space-between;
  gap: 1rem;
}

dd {
  margin: 0;
  text-align: right;
}

button {
  padding: 0.6rem 0.75rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-raised);
  color: var(--text-primary);
}

.approve {
  border-color: var(--accent-success);
  color: var(--accent-success);
}

.danger {
  border-color: var(--accent-danger);
  color: var(--accent-danger);
}
</style>
