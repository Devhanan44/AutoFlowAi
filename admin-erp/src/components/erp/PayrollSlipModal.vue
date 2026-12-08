<script setup>
import { reactive, watch } from 'vue'
import ModalDrawer from '@/components/common/ModalDrawer.vue'

const props = defineProps({ open: Boolean, employees: { type: Array, default: () => [] } })
const emit = defineEmits(['update:open', 'generate'])
const form = reactive({ employee_id: '', month: new Date().toISOString().slice(0, 7) })

watch(
  () => props.employees,
  (employees) => {
    if (!form.employee_id && employees.length) form.employee_id = employees[0].id
  },
  { immediate: true },
)
</script>

<template>
  <ModalDrawer :open="open" title="Generate salary slip" @update:open="emit('update:open', $event)">
    <form class="payroll-form" @submit.prevent="emit('generate', { employee_id: Number(form.employee_id), month: form.month })">
      <label v-if="employees.length">
        Employee
        <select v-model="form.employee_id" required>
          <option value="" disabled>Select employee</option>
          <option v-for="employee in employees" :key="employee.id" :value="employee.id">
            {{ employee.full_name || employee.name || `Employee ${employee.id}` }}
          </option>
        </select>
      </label>
      <label v-else>
        Employee ID
        <input v-model.number="form.employee_id" type="number" min="1" required />
      </label>
      <label>Payroll month<input v-model="form.month" type="month" required /></label>
      <button type="submit" :disabled="!form.employee_id">Generate PDF</button>
    </form>
  </ModalDrawer>
</template>

<style scoped>
.payroll-form {
  display: grid;
  gap: 1rem;
}

label {
  display: grid;
  gap: 0.4rem;
  color: var(--text-muted);
}

input,
select {
  padding: 0.7rem;
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-sm);
  background: var(--bg-app);
  color: var(--text-primary);
}

button {
  padding: 0.7rem;
  border: 0;
  border-radius: var(--radius-sm);
  background: var(--accent-primary);
  color: var(--bg-sidebar);
  font-weight: 700;
}
</style>
