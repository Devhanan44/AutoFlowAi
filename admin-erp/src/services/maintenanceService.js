const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1')
  .replace(/\/+$/, '')

async function request(path, { method = 'GET', query, body } = {}) {
  const url = new URL(`${API_BASE_URL}${path}`, window.location.origin)
  if (query) {
    for (const [key, value] of Object.entries(query)) {
      if (value !== undefined && value !== null && value !== '') {
        url.searchParams.set(key, String(value))
      }
    }
  }

  const headers = new Headers()
  const accessToken = window.localStorage.getItem('access_token')
  if (accessToken) headers.set('Authorization', `Bearer ${accessToken}`)
  if (body !== undefined) headers.set('Content-Type', 'application/json')

  const response = await fetch(url, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  if (response.status === 204) return null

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
    const detail = payload?.detail ?? payload?.message
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg || String(item)).join('; ')
      : typeof detail === 'string' && detail.trim()
        ? detail
        : `Request failed (${response.status})`
    throw new Error(message)
  }
  return payload
}

export const maintenanceService = {
  getWorkOrders(filters = {}) {
    return request('/maintenance/work-orders/', { query: filters })
  },
  createWorkOrder(payload) {
    return request('/maintenance/work-orders/', { method: 'POST', body: payload })
  },
  updateWorkOrder(id, payload) {
    return request(`/maintenance/work-orders/${encodeURIComponent(id)}`, {
      method: 'PATCH',
      body: payload,
    })
  },
  deleteWorkOrder(id) {
    return request(`/maintenance/work-orders/${encodeURIComponent(id)}`, { method: 'DELETE' })
  },
  getVehicles() {
    return request('/vehicles/fleet')
  },
  getMechanics() {
    return request('/staff/', { query: { active: true, limit: 500 } })
  },
  getInspections() {
    return request('/staff/inspections', { query: { limit: 500 } })
  },
}
