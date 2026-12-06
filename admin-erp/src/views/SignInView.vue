<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()
const email = ref('abdulhananjaved4412@gmail.com')
const password = ref('')
const showRecoveryMessage = ref(false)

async function submit() {
  const signedIn = await auth.login(email.value, password.value)
  if (!signedIn) return

  const requestedPath = typeof route.query.redirect === 'string' ? route.query.redirect : ''
  const destination = requestedPath.startsWith('/') && !requestedPath.startsWith('//')
    ? requestedPath
    : '/dashboard'
  await router.replace(destination)
}
</script>

<template>
  <main class="grid min-h-screen bg-af-bg-surface lg:grid-cols-[minmax(360px,0.72fr)_1fr]">
    <section class="relative hidden min-h-screen overflow-hidden bg-af-bg-sidebar px-12 py-16 text-af-text-inverse lg:flex lg:flex-col lg:justify-between xl:px-20">
      <span class="pointer-events-none absolute -bottom-28 left-1/2 -translate-x-1/2 select-none text-[38rem] font-black leading-none text-af-text-inverse/[0.035]" aria-hidden="true">A</span>
      <div class="relative z-10">
        <p class="text-5xl font-bold tracking-tight">AutoFlow AI</p>
        <p class="mt-2 text-2xl text-af-text-inverse/90">Fleet Operations Platform</p>
      </div>
      <p class="relative z-10 max-w-md self-center text-center text-2xl leading-relaxed text-af-text-inverse/90">
        Secure Access to Your Fleet Command Center.
      </p>
      <div class="relative z-10 flex items-center gap-2 text-sm text-af-text-inverse/70">
        <span class="h-2.5 w-2.5 rounded-full bg-af-accent-success"></span>
        Secure administrator and staff sign-in
      </div>
    </section>

    <section class="flex min-h-screen items-center justify-center px-5 py-10 sm:px-8">
      <div class="w-full max-w-[520px]">
        <div class="mb-8 text-center lg:hidden">
          <p class="text-3xl font-bold tracking-tight text-af-text-primary">AutoFlow AI</p>
          <p class="mt-1 text-af-text-secondary">Fleet Operations Platform</p>
        </div>

        <form class="rounded-xl border border-af-border-subtle bg-af-bg-card px-6 py-8 shadow-xl sm:px-10 sm:py-11" @submit.prevent="submit">
          <h1 class="mb-9 text-center text-3xl font-bold tracking-tight text-af-text-primary sm:text-4xl">
            Sign In to AutoFlow AI
          </h1>

          <label class="mb-4 flex min-h-[62px] items-center gap-4 rounded-xl border border-af-border-strong px-4 transition focus-within:border-af-accent-primary focus-within:ring-2 focus-within:ring-af-accent-primary/15">
            <svg class="h-5 w-5 shrink-0 text-af-text-muted" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
              <circle cx="12" cy="8" r="4" />
              <path d="M5 21v-2a7 7 0 0 1 14 0v2" />
            </svg>
            <input
              v-model="email"
              type="email"
              name="email"
              autocomplete="username"
              required
              class="w-full bg-transparent text-base text-af-text-primary outline-none placeholder:text-af-text-muted"
              placeholder="Email Address"
              aria-label="Email Address"
            />
          </label>

          <label class="flex min-h-[62px] items-center gap-4 rounded-xl border border-af-border-strong px-4 transition focus-within:border-af-accent-primary focus-within:ring-2 focus-within:ring-af-accent-primary/15">
            <svg class="h-5 w-5 shrink-0 text-af-text-muted" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
              <rect x="4" y="10" width="16" height="11" rx="2" />
              <path d="M8 10V7a4 4 0 0 1 8 0v3" />
            </svg>
            <input
              v-model="password"
              type="password"
              name="password"
              autocomplete="current-password"
              required
              class="w-full bg-transparent text-base text-af-text-primary outline-none placeholder:text-af-text-muted"
              placeholder="Password"
              aria-label="Password"
            />
          </label>

          <div class="mt-3 flex justify-end">
            <button
              type="button"
              class="text-sm text-af-text-secondary underline underline-offset-2 hover:text-af-accent-primary"
              @click="showRecoveryMessage = !showRecoveryMessage"
            >
              Forgot Password?
            </button>
          </div>
          <p v-if="showRecoveryMessage" class="mt-3 rounded-lg bg-af-bg-subtle px-3 py-2 text-sm text-af-text-secondary" role="status">
            For account recovery, contact your Fleet Administrator.
          </p>

          <p v-if="auth.error" class="mt-5 rounded-lg border border-af-accent-danger/30 bg-af-accent-danger-soft px-4 py-3 text-sm text-af-accent-danger" role="alert">
            {{ auth.error }}
          </p>

          <button
            type="submit"
            :disabled="auth.loading"
            class="mt-8 flex min-h-[60px] w-full items-center justify-center rounded-xl bg-af-accent-primary px-5 text-lg font-semibold text-af-text-inverse shadow-sm transition hover:brightness-95 focus:outline-none focus:ring-2 focus:ring-af-accent-primary focus:ring-offset-2 disabled:cursor-wait disabled:opacity-70"
          >
            {{ auth.loading ? 'Signing In…' : 'Sign In' }}
          </button>

          <p class="mt-10 text-center text-sm leading-6 text-af-text-secondary">
            Don't have an account? Contact your Fleet Administrator.
          </p>
        </form>
      </div>
    </section>
  </main>
</template>
