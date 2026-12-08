<script setup>
import { onMounted, ref } from 'vue'
import KycReviewCard from '@/components/kyc-vision/KycReviewCard.vue'
import DamageComparisonView from '@/components/kyc-vision/DamageComparisonView.vue'
import { useDynamicAlert } from '@/composables/useDynamicAlert'
import { useKycAuditStore } from '@/stores/kycAuditStore'

const audit = useKycAuditStore()
const { pushAlert } = useDynamicAlert()
const bookingId = ref('')

onMounted(async () => {
  try {
    await audit.fetchKycQueue()
  } catch (error) {
    pushAlert(error.message, 'warning')
  }
})

async function blacklist(record) {
  try {
    await audit.toggleUserBlacklist(record.user_id, { is_blacklisted: true })
    pushAlert('User blacklist status updated.', 'success')
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
}

async function reviewDamage({ bookingId: id, payload }) {
  try {
    const result = await audit.runDamageAudit(id, payload)
    pushAlert(result?.summary || 'Damage audit completed.', 'success')
  } catch (error) {
    pushAlert(error.message, 'danger')
  }
}

function markVerified() {
  pushAlert('KYC verification review endpoint is not available in the backend yet.', 'warning')
}
</script>

<template>
  <section class="page">
    <header class="page-heading">
      <div><p class="eyebrow">TRUST & SAFETY</p><h1>KYC and damage audit</h1><p>Review identity checks and vehicle condition comparisons.</p></div>
      <button type="button" @click="audit.fetchKycQueue">Refresh queue</button>
    </header>
    <p v-if="audit.error" class="notice" role="status">{{ audit.error }}</p>
    <section>
      <div class="section-title"><h2>Pending identity reviews</h2><span>{{ audit.kycQueue.length }} records</span></div>
      <p v-if="audit.loading" class="muted">Loading KYC queue…</p>
      <div v-else-if="audit.kycQueue.length" class="kyc-grid">
        <KycReviewCard
          v-for="record in audit.kycQueue"
          :key="record.id || record.user_id"
          :record="record"
          @approve="markVerified"
          @blacklist="blacklist"
        />
      </div>
      <p v-else class="muted">No KYC records are waiting for review.</p>
    </section>
    <section class="damage-section">
      <label>Booking ID for damage comparison<input v-model.trim="bookingId" inputmode="numeric" /></label>
      <DamageComparisonView :booking-id="bookingId" @audit="reviewDamage" />
    </section>
  </section>
</template>

<style scoped>
.page {
  display: grid;
  gap: 1.6rem;
}

.page-heading,
.section-title {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 1rem;
}

h1,
h2,
.page-heading p {
  margin: 0;
}

h1 {
  margin: 0.3rem 0;
  font-size: clamp(1.8rem, 3vw, 2.4rem);
}

.page-heading p:not(.eyebrow),
.muted,
.section-title span {
  color: var(--text-muted);
}

.eyebrow {
  margin: 0;
  color: var(--accent-primary);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.13em;
}

.page-heading button {
  padding: 0.6rem 0.8rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--text-primary);
}

.notice {
  overflow-wrap: anywhere;
  color: var(--accent-warning);
}

.kyc-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr));
  gap: 1rem;
  margin-top: 1rem;
}

.damage-section {
  display: grid;
  max-width: 50rem;
  gap: 0.7rem;
}

.damage-section > label {
  display: grid;
  max-width: 16rem;
  gap: 0.4rem;
  color: var(--text-muted);
}

input {
  padding: 0.65rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--text-primary);
}

@media (max-width: 560px) {
  .page-heading {
    flex-direction: column;
  }
}
</style>
