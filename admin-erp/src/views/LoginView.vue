<script setup>
import { reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const form = reactive({ email: '', password: '' })
const errorMessage = ref('')

async function submit() {
  errorMessage.value = ''
  try {
    await auth.login(form.email, form.password)
    const redirect = typeof route.query.redirect === 'string' ? route.query.redirect : ''
    const safeRedirect = redirect.startsWith('/') && !redirect.startsWith('//') ? redirect : '/dashboard'
    await router.replace(safeRedirect)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : 'Unable to sign in'
  }
}
</script>

<template>
  <section class="login-card">
    <p class="eyebrow">TEAM ACCESS</p>
    <h2>Welcome back</h2>
    <p class="subheading">Sign in with your AutoFlow staff account.</p>
    <form @submit.prevent="submit">
      <label>Email address<input v-model.trim="form.email" type="email" autocomplete="username" required /></label>
      <label>Password<input v-model="form.password" type="password" autocomplete="current-password" required /></label>
      <p v-if="errorMessage" class="error" role="alert">{{ errorMessage }}</p>
      <button type="submit" :disabled="auth.loading">
        {{ auth.loading ? 'Signing in…' : 'Sign in' }}
      </button>
    </form>
  </section>
</template>

<style scoped>
.login-card {
  width: min(27rem, 100%);
}

.eyebrow {
  color: var(--accent-primary);
  font-size: 0.7rem;
  font-weight: 750;
  letter-spacing: 0.15em;
}

h2 {
  margin: 0.4rem 0;
  font-size: 2rem;
}

.subheading {
  margin: 0 0 1.8rem;
  color: var(--text-muted);
}

form {
  display: grid;
  gap: 1.1rem;
}

label {
  display: grid;
  gap: 0.45rem;
  color: var(--text-muted);
  font-size: 0.85rem;
}

input {
  padding: 0.8rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--text-primary);
}

button {
  padding: 0.85rem;
  border: 0;
  border-radius: var(--radius-sm);
  background: var(--accent-primary);
  color: var(--bg-sidebar);
  font-weight: 750;
}

.error {
  margin: 0;
  color: var(--accent-danger);
}
</style>
