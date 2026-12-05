import { createRouter, createWebHistory } from 'vue-router'

import AdminShellLayout from '@/layouts/AdminShellLayout.vue'
import AuthLayout from '@/layouts/AuthLayout.vue'
import { useAuthStore } from '@/stores/authStore'
import LoginView from '@/views/LoginView.vue'
import DashboardOverviewView from '@/views/DashboardOverviewView.vue'
import FleetInventoryView from '@/views/FleetInventoryView.vue'
import LiveGeoFenceView from '@/views/LiveGeoFenceView.vue'
import BookingsSettlementView from '@/views/BookingsSettlementView.vue'
import KycDamageAuditView from '@/views/KycDamageAuditView.vue'
import CorporateLeasingView from '@/views/CorporateLeasingView.vue'
import WorkshopInventoryView from '@/views/WorkshopInventoryView.vue'
import StaffPayrollView from '@/views/StaffPayrollView.vue'

const adminRoles = ['admin', 'staff']

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      component: AuthLayout,
      children: [{ path: '', name: 'login', component: LoginView }],
    },
    {
      path: '/',
      component: AdminShellLayout,
      meta: { requiresAuth: true, roles: adminRoles },
      children: [
        { path: '', redirect: { name: 'dashboard' } },
        { path: 'dashboard', name: 'dashboard', component: DashboardOverviewView },
        { path: 'fleet', name: 'fleet', component: FleetInventoryView },
        { path: 'geofence', name: 'geofence', component: LiveGeoFenceView },
        { path: 'bookings', name: 'bookings', component: BookingsSettlementView },
        { path: 'kyc-audit', name: 'kyc-audit', component: KycDamageAuditView },
        { path: 'corporate', name: 'corporate', component: CorporateLeasingView },
        { path: 'workshop', name: 'workshop', component: WorkshopInventoryView },
        { path: 'payroll', name: 'payroll', component: StaffPayrollView },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: { name: 'dashboard' } },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (to.meta.requiresAuth) {
    if (!auth.token) return { name: 'login', query: { redirect: to.fullPath } }
    if (!auth.user) {
      try {
        await auth.fetchMe()
      } catch {
        auth.logout()
        return { name: 'login', query: { redirect: to.fullPath } }
      }
    }
    if (to.meta.roles && !to.meta.roles.includes(auth.role)) return { name: 'dashboard' }
  }
  if (to.name === 'login' && auth.token) {
    if (!auth.user) {
      try {
        await auth.fetchMe()
      } catch {
        auth.logout()
        return true
      }
    }
    return { name: 'dashboard' }
  }
  return true
})

export default router
