const pkrFormatter = new Intl.NumberFormat('en-PK', {
  style: 'currency',
  currency: 'PKR',
  maximumFractionDigits: 0,
})

const dateFormatter = new Intl.DateTimeFormat('en-PK', {
  year: 'numeric',
  month: 'short',
  day: 'numeric',
})

export function useFormatters() {
  function formatPkr(value) {
    const amount = Number(value)
    return Number.isFinite(amount) ? pkrFormatter.format(amount) : '—'
  }

  function formatSpeed(value) {
    const speed = Number(value)
    return Number.isFinite(speed) ? `${speed.toFixed(0)} km/h` : '—'
  }

  function formatMileage(value) {
    const mileage = Number(value)
    return Number.isFinite(mileage) ? `${mileage.toLocaleString()} km` : '—'
  }

  function formatDate(value) {
    if (!value) return '—'
    const parsedDate = new Date(value)
    return Number.isNaN(parsedDate.getTime()) ? '—' : dateFormatter.format(parsedDate)
  }

  return { formatPkr, formatSpeed, formatMileage, formatDate }
}
