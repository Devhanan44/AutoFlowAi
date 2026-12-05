import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { normalizeApiError } from '@/composables/useApiFetch'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1')
  .replace(/\/+$/, '')

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('autoflow_access_token') || '')
  const user = ref(null)
  const role = computed(() => user.value?.role || '')
  const isAuthenticated = computed(() => Boolean(token.value && user.value))
  const loading = ref(false)
  const error = ref('')

  async function login(email, password) {
    loading.value = true
    error.value = ''
    try {
      const body = new URLSearchParams({ username: email, password })
      const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body,
      })
      const payload = await response.json().catch(() => null)
      if (!response.ok) throw new Error(normalizeApiError(payload, response.status))
      if (!payload?.access_token) throw new Error('The login response did not include an access token')
      token.value = payload.access_token
      localStorage.setItem('autoflow_access_token', token.value)
      user.value = {
        ...(user.value || {}),
        full_name: payload.full_name,
        role: payload.role,
      }
      await fetchMe()
      return user.value
    } catch (requestError) {
      error.value = requestError instanceof Error ? requestError.message : 'Login failed'
      logout()
      throw requestError
    } finally {
      loading.value = false
    }
  }

  async function fetchMe() {
    if (!token.value) throw new Error('You are not signed in')
    loading.value = true
    error.value = ''
    try {
      const response = await fetch(`${API_BASE_URL}/auth/me`, {
        headers: { Authorization: `Bearer ${token.value}` },
      })
      const payload = await response.json().catch(() => null)
      if (!response.ok) throw new Error(normalizeApiError(payload, response.status))
      user.value = payload
      return user.value
    } catch (requestError) {
      error.value = requestError instanceof Error ? requestError.message : 'Could not load your profile'
      throw requestError
    } finally {
      loading.value = false
    }
  }

  function logout() {
    token.value = ''
    user.value = null
    localStorage.removeItem('autoflow_access_token')
  }

  return { token, user, role, isAuthenticated, loading, error, login, fetchMe, logout }
})
