import { ref } from 'vue'

const alerts = ref([])
let nextAlertId = 1

export function useDynamicAlert() {
  function pushAlert(message, type = 'info', duration = 5000) {
    const alert = {
      id: nextAlertId++,
      message: String(message),
      type: ['success', 'warning', 'danger', 'info'].includes(type) ? type : 'info',
    }
    alerts.value.push(alert)
    if (duration > 0) {
      window.setTimeout(() => dismissAlert(alert.id), duration)
    }
    return alert.id
  }

  function dismissAlert(id) {
    alerts.value = alerts.value.filter((alert) => alert.id !== id)
  }

  return { alerts, pushAlert, dismissAlert }
}
