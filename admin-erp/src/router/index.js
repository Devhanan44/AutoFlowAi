import { createRouter, createWebHistory } from 'vue-router'

import AdminShellLayout from '@/layouts/AdminShellLayout.vue'
import DashboardOverviewView from '@/views/DashboardOverviewView.vue'
import FleetInventoryView from '@/views/FleetInventoryView.vue'
import ComplianceSafetyView from '@/views/ComplianceSafetyView.vue'
import LiveGeoFenceView from '@/views/LiveGeoFenceView.vue'
import StaffManagementView from '@/views/StaffManagementView.vue'
import WorkshopInventoryView from '@/views/WorkshopInventoryView.vue'
import MaintenanceView from '@/views/MaintenanceView.vue'
import SignInView from '@/views/SignInView.vue'
import { useAuthStore } from '@/stores/authStore'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: AdminShellLayout,
      children: [
        { path: '', redirect: { name: 'dashboard' } },
        {
          path: 'dashboard',
          name: 'dashboard',
          component: DashboardOverviewView,
          meta: { title: 'Executive Fleet & Operations Command Center', requiresAuth: true },
        },
        {
          path: 'fleet-assets',
          name: 'fleet-assets',
          component: FleetInventoryView,
          meta: { title: 'Fleet & Assets Overview', requiresAuth: true },
        },
        {
          path: 'live-map',
          name: 'live-map',
          component: () => import('@/views/LiveOperationsMapView.vue'),
          meta: { title: 'Live Operations Map', requiresAuth: true },
        },
        {
          path: 'compliance-safety',
          name: 'compliance-safety',
          component: ComplianceSafetyView,
          meta: { title: 'Compliance & Safety Hub', requiresAuth: true },
        },
        {
          path: 'geofencing-alerts',
          name: 'geofencing-alerts',
          component: LiveGeoFenceView,
          meta: { title: 'Geofencing & Alerts', requiresAuth: true },
        },
        {
          path: 'staff',
          name: 'staff',
          component: StaffManagementView,
          meta: { title: 'Staff Management', requiresAuth: true },
        },
        {
          path: 'workshop-inventory',
          name: 'workshop-inventory',
          component: WorkshopInventoryView,
          meta: { title: 'Workshop Inventory & Maintenance', requiresAuth: true },
        },
        {
          path: 'maintenance',
          name: 'maintenance',
          component: MaintenanceView,
          meta: { title: 'Vehicle Maintenance & Work Orders', requiresAuth: true },
        },
        {
          path: 'reports-analytics',
          name: 'reports-analytics',
          component: () => import('@/views/ReportsAnalyticsView.vue'),
          meta: { title: 'Reports & Analytics', requiresAuth: true },
        },
      ],
    },
    { path: '/sign-in', name: 'sign-in', component: SignInView, meta: { guestOnly: true } },
    { path: '/:pathMatch(.*)*', redirect: { name: 'dashboard' } },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  const signedIn = await auth.initialize()

  if (to.meta.requiresAuth && !signedIn) {
    return { name: 'sign-in', query: { redirect: to.fullPath } }
  }
  if (to.meta.guestOnly && signedIn) {
    return { name: 'dashboard' }
  }
  return true
})

export default router
