import { computed, ref } from 'vue'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1')
  .replace(/\/+$/, '')

export function normalizeApiError(payload, status) {
  const detail = payload?.detail ?? payload?.message
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg || String(item)).join('; ')
  }
  if (typeof detail === 'string' && detail.trim()) return detail
  return `Request failed${status ? ` (${status})` : ''}`
}

export function useApiFetch() {
  const activeRequests = ref(0)
  const error = ref('')
  const loading = computed(() => activeRequests.value > 0)

  async function request(path, options = {}) {
    const {
      method = 'GET',
      query,
      body,
      headers: suppliedHeaders = {},
      signal,
    } = options
    const url = new URL(
      `${API_BASE_URL}${path.startsWith('/') ? path : `/${path}`}`,
      window.location.origin,
    )
    if (query) {
      for (const [key, value] of Object.entries(query)) {
        if (value !== undefined && value !== null && value !== '') {
          url.searchParams.set(key, String(value))
        }
      }
    }

    const headers = new Headers(suppliedHeaders)
    const accessToken = window.localStorage.getItem('access_token')
    if (accessToken && !headers.has('Authorization')) {
      headers.set('Authorization', `Bearer ${accessToken}`)
    }

    let requestBody
    if (body !== undefined && body !== null) {
      if (body instanceof FormData || body instanceof Blob || body instanceof URLSearchParams) {
        requestBody = body
        if (body instanceof URLSearchParams && !headers.has('Content-Type')) {
          headers.set('Content-Type', 'application/x-www-form-urlencoded;charset=UTF-8')
        }
      } else {
        headers.set('Content-Type', 'application/json')
        requestBody = JSON.stringify(body)
      }
    }

    activeRequests.value += 1
    error.value = ''
    try {
      const response = await fetch(url, {
        method,
        headers,
        body: requestBody,
        signal,
      })
      const responseText = await response.text()
      let payload = null
      if (responseText) {
        try {
          payload = JSON.parse(responseText)
        } catch {
          payload = { detail: responseText }
        }
      }
      if (!response.ok) {
        throw new Error(normalizeApiError(payload, response.status))
      }
      return payload
    } catch (requestError) {
      error.value =
        requestError instanceof Error ? requestError.message : 'An unexpected request error occurred'
      throw requestError
    } finally {
      activeRequests.value -= 1
    }
  }

  return { request, loading, error }
}
