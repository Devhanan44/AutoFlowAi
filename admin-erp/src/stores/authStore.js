import { defineStore } from 'pinia'
import { ref } from 'vue'
import { normalizeApiError, useApiFetch } from '@/composables/useApiFetch'

const TOKEN_KEY = 'access_token'
const ADMIN_ROLES = new Set(['admin', 'staff'])

export const useAuthStore = defineStore('auth', () => {
  const { request } = useApiFetch()
  const user = ref(null)
  const initialized = ref(false)
  const loading = ref(false)
  const error = ref('')

  function clearSession() {
    window.localStorage.removeItem(TOKEN_KEY)
    user.value = null
  }

  async function initialize() {
    if (initialized.value) return Boolean(user.value)
    const token = window.localStorage.getItem(TOKEN_KEY)
    if (!token) {
      initialized.value = true
      return false
    }

    loading.value = true
    try {
      const profile = await request('/auth/me')
      if (!ADMIN_ROLES.has(profile.role)) {
        clearSession()
        return false
      }
      user.value = profile
      return true
    } catch {
      clearSession()
      return false
    } finally {
      initialized.value = true
      loading.value = false
    }
  }

  async function login(email, password) {
    loading.value = true
    error.value = ''
    try {
      const form = new URLSearchParams({ username: email.trim(), password })
      const tokenResponse = await request('/auth/login', { method: 'POST', body: form })
      if (!ADMIN_ROLES.has(tokenResponse.role)) {
        throw new Error('This account does not have administrator or staff access.')
      }

      window.localStorage.setItem(TOKEN_KEY, tokenResponse.access_token)
      const profile = await request('/auth/me')
      if (!ADMIN_ROLES.has(profile.role)) {
        throw new Error('This account does not have administrator or staff access.')
      }
      user.value = profile
      initialized.value = true
      return true
    } catch (loginError) {
      clearSession()
      error.value = normalizeApiError(
        { detail: loginError instanceof Error ? loginError.message : '' },
        0,
      )
      return false
    } finally {
      loading.value = false
    }
  }

  function logout() {
    clearSession()
    initialized.value = true
    error.value = ''
  }

  return { user, initialized, loading, error, initialize, login, logout }
})
