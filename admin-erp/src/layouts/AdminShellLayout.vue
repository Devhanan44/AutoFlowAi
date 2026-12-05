<script setup>
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import { useDynamicAlert } from '@/composables/useDynamicAlert'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const { alerts, dismissAlert } = useDynamicAlert()
const navigation = [
  { label: 'Overview', name: 'dashboard', icon: '◫' },
  { label: 'Fleet inventory', name: 'fleet', icon: '▰' },
  { label: 'Live geo-fence', name: 'geofence', icon: '⌖' },
  { label: 'Bookings', name: 'bookings', icon: '▤' },
  { label: 'KYC & damage audit', name: 'kyc-audit', icon: '✓' },
  { label: 'Corporate leasing', name: 'corporate', icon: '▧' },
  { label: 'Workshop', name: 'workshop', icon: '⚙' },
  { label: 'Staff payroll', name: 'payroll', icon: '৳' },
]

function logout() {
  auth.logout()
  router.replace({ name: 'login' })
}
</script>

<template>
  <div class="admin-shell">
    <aside class="sidebar">
      <RouterLink class="brand" :to="{ name: 'dashboard' }">
        <span class="brand-mark">A</span>
        <span><strong>AutoFlow</strong><small>ADMIN ERP</small></span>
      </RouterLink>
      <p class="nav-caption">WORKSPACE</p>
      <nav class="navigation" aria-label="Main navigation">
        <RouterLink
          v-for="item in navigation"
          :key="item.name"
          :to="{ name: item.name }"
          class="nav-link"
          :class="{ active: route.name === item.name }"
        >
          <span class="nav-icon" aria-hidden="true">{{ item.icon }}</span>
          <span>{{ item.label }}</span>
        </RouterLink>
      </nav>
      <div class="sidebar-bottom">
        <span class="online-dot"></span>
        <span>Operations console</span>
      </div>
    </aside>

    <div class="main-column">
      <header class="topbar">
        <div>
          <span class="topbar-kicker">ENTERPRISE ERP</span>
          <strong>{{ navigation.find((item) => item.name === route.name)?.label || 'Operations' }}</strong>
        </div>
        <div class="profile">
          <div class="profile-copy">
            <strong>{{ auth.user?.full_name || 'Team member' }}</strong>
            <span>{{ auth.role || 'staff' }}</span>
          </div>
          <button class="logout-button" type="button" @click="logout">Sign out</button>
        </div>
      </header>
      <main class="page-content">
        <RouterView />
      </main>
    </div>
    <div class="alert-stack" aria-live="polite">
      <div v-for="alert in alerts" :key="alert.id" class="toast" :class="`toast-${alert.type}`">
        <span>{{ alert.message }}</span>
        <button type="button" aria-label="Dismiss notification" @click="dismissAlert(alert.id)">×</button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.admin-shell {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 16.5rem minmax(0, 1fr);
}

.sidebar {
  position: sticky;
  top: 0;
  display: flex;
  flex-direction: column;
  height: 100vh;
  padding: 1.5rem 1rem 1rem;
  background: var(--bg-sidebar);
  border-right: 1px solid var(--border-subtle);
}

.brand {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.25rem 0.65rem 2rem;
}

.brand-mark {
  display: grid;
  width: 2.5rem;
  aspect-ratio: 1;
  place-items: center;
  border-radius: var(--radius-sm);
  color: var(--bg-sidebar);
  background: var(--accent-primary);
  font-weight: 900;
}

.brand small,
.profile-copy span,
.topbar-kicker {
  display: block;
  color: var(--text-muted);
  font-size: 0.7rem;
  letter-spacing: 0.1em;
}

.nav-caption {
  padding: 0 0.75rem;
  color: var(--text-muted);
  font-size: 0.68rem;
  letter-spacing: 0.14em;
}

.navigation {
  display: grid;
  gap: 0.3rem;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 0.8rem;
  min-height: 2.8rem;
  padding: 0 0.75rem;
  border-radius: var(--radius-sm);
  color: var(--text-muted);
  font-size: 0.9rem;
}

.nav-link:hover,
.nav-link.active {
  color: var(--text-primary);
  background: var(--bg-raised);
}

.nav-link.active .nav-icon {
  color: var(--accent-primary);
}

.nav-icon {
  width: 1.3rem;
  text-align: center;
}

.sidebar-bottom {
  display: flex;
  align-items: center;
  gap: 0.6rem;
  margin-top: auto;
  padding: 1rem 0.75rem 0;
  border-top: 1px solid var(--border-subtle);
  color: var(--text-muted);
  font-size: 0.8rem;
}

.online-dot {
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  background: var(--accent-success);
}

.main-column {
  min-width: 0;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 3;
  display: flex;
  min-height: 5rem;
  align-items: center;
  justify-content: space-between;
  padding: 0.75rem clamp(1.25rem, 3vw, 3rem);
  border-bottom: 1px solid var(--border-subtle);
  background: color-mix(in srgb, var(--bg-app), transparent 5%);
  backdrop-filter: blur(1rem);
}

.topbar-kicker {
  margin-bottom: 0.25rem;
  font-size: 0.6rem;
}

.profile {
  display: flex;
  align-items: center;
  gap: 1rem;
}

.profile-copy {
  text-align: right;
}

.profile-copy span {
  margin-top: 0.2rem;
  text-transform: capitalize;
}

.logout-button {
  padding: 0.55rem 0.8rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  color: var(--text-primary);
}

.page-content {
  max-width: 1600px;
  margin: 0 auto;
  padding: clamp(1.25rem, 3vw, 3rem);
}

.alert-stack {
  position: fixed;
  z-index: 10;
  right: 1rem;
  bottom: 1rem;
  display: grid;
  width: min(24rem, calc(100vw - 2rem));
  gap: 0.6rem;
}

.toast {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.8rem;
  padding: 0.9rem 1rem;
  border: 1px solid var(--border-subtle);
  border-left: 3px solid var(--accent-info);
  border-radius: var(--radius-sm);
  background: var(--bg-surface);
  box-shadow: var(--shadow-panel);
}

.toast-success {
  border-left-color: var(--accent-success);
}

.toast-warning {
  border-left-color: var(--accent-warning);
}

.toast-danger {
  border-left-color: var(--accent-danger);
}

.toast button {
  border: 0;
  background: transparent;
  color: var(--text-muted);
  font-size: 1.2rem;
}

@media (max-width: 900px) {
  .admin-shell {
    grid-template-columns: 4.5rem minmax(0, 1fr);
  }

  .sidebar {
    padding-inline: 0.5rem;
  }

  .brand {
    justify-content: center;
    padding-inline: 0;
  }

  .brand > span:last-child,
  .nav-caption,
  .nav-link span:last-child,
  .sidebar-bottom {
    display: none;
  }

  .navigation {
    justify-items: center;
  }

  .nav-link {
    width: 3rem;
    justify-content: center;
    padding: 0;
  }
}

@media (max-width: 560px) {
  .topbar {
    align-items: flex-start;
  }

  .profile-copy {
    display: none;
  }
}
</style>
