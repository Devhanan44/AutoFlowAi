<template>
  <main class="auth-layout">
    <section class="auth-brand">
      <p class="eyebrow">AUTOFLOW AI</p>
      <h1>Enterprise operations, in motion.</h1>
      <p>Fleet intelligence, safer trips, and a clearer view of every operation.</p>
    </section>
    <section class="auth-content">
      <RouterView />
    </section>
  </main>
</template>

<style scoped>
.auth-layout {
  min-height: 100vh;
  display: grid;
  grid-template-columns: minmax(18rem, 0.9fr) minmax(22rem, 1.1fr);
  background: var(--bg-app);
}

.auth-brand,
.auth-content {
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: clamp(2rem, 8vw, 8rem);
}

.auth-brand {
  background: var(--bg-sidebar);
}

.auth-brand h1 {
  max-width: 12ch;
  font-size: clamp(2.6rem, 5vw, 5rem);
  line-height: 1.02;
}

.auth-brand p {
  color: var(--text-muted);
  max-width: 34rem;
}

.eyebrow {
  color: var(--accent-primary) !important;
  font-weight: 800;
  letter-spacing: 0.16em;
}

.auth-content {
  align-items: center;
}

@media (max-width: 760px) {
  .auth-layout {
    grid-template-columns: 1fr;
  }

  .auth-brand {
    padding: 2rem;
  }

  .auth-brand h1 {
    font-size: 2.4rem;
  }
}
</style>
