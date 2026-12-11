import { normalizeApiError } from '@/composables/useApiFetch'

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1')
  .replace(/\/+$/, '')

function extractFilename(contentDisposition, fallbackName) {
  if (!contentDisposition) return fallbackName
  const match = /filename="?([^"]+)"?/i.exec(contentDisposition)
  return match?.[1] || fallbackName
}

function triggerFileDownload(blob, filename) {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}

export function useReportExport() {
  async function downloadBackendReport({
    reportId = 'full-report',
    format = 'PDF',
    dateRange = '30d',
    sections = null,
    filename = '',
  }) {
    const normalizedFormat = String(format).toUpperCase() === 'CSV' ? 'CSV' : 'PDF'
    const url = new URL(`${API_BASE_URL}/reports/export`, window.location.origin)
    url.searchParams.set('report_id', reportId)
    url.searchParams.set('format', normalizedFormat)
    url.searchParams.set('range', dateRange)
    if (Array.isArray(sections) && sections.length) {
      url.searchParams.set('sections', sections.join(','))
    }
    if (filename && filename.trim()) {
      url.searchParams.set('filename', filename.trim())
    }

    const headers = new Headers()
    const accessToken = window.localStorage.getItem('access_token')
    if (accessToken) {
      headers.set('Authorization', `Bearer ${accessToken}`)
    }

    const response = await fetch(url, { method: 'GET', headers })
    if (!response.ok) {
      let payload = null
      const text = await response.text()
      if (text) {
        try {
          payload = JSON.parse(text)
        } catch {
          payload = { detail: text }
        }
      }
      throw new Error(normalizeApiError(payload, response.status))
    }

    const blob = await response.blob()
    const fallbackExt = normalizedFormat.toLowerCase()
    const fallbackName = `${filename || `autoflow-${reportId}`}-${dateRange}.${fallbackExt}`
    const resolvedFilename = extractFilename(
      response.headers.get('Content-Disposition'),
      fallbackName,
    )
    triggerFileDownload(blob, resolvedFilename)
    return resolvedFilename
  }

  async function exportComplianceReport(reportId, format, dateRange) {
    const filename = await downloadBackendReport({ reportId, format, dateRange })
    return `Downloaded ${filename}`
  }

  async function exportFullReport(options, dateRange) {
    const filename = await downloadBackendReport({
      reportId: 'full-report',
      format: options.format,
      dateRange,
      sections: options.sections,
      filename: options.filename,
    })
    return `Downloaded ${filename}`
  }

  return {
    exportComplianceReport,
    exportFullReport,
  }
}
