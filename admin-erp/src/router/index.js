import { createRouter, createWebHistory } from 'vue-router'

import AdminShellLayout from '@/layouts/AdminShellLayout.vue'
import DashboardOverviewView from '@/views/DashboardOverviewView.vue'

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
          meta: { title: 'Executive Fleet & Operations Command Center' },
        },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: { name: 'dashboard' } },
  ],
})

export default router
