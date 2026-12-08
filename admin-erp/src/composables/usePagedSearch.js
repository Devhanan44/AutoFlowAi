import { computed, ref, toValue, watch } from 'vue'

export function usePagedSearch(items, getSearchText, pageSize = 5) {
  const query = ref('')
  const page = ref(1)
  const filteredItems = computed(() => {
    const term = query.value.trim().toLocaleLowerCase()
    const source = toValue(items) ?? []
    return term
      ? source.filter((item) => getSearchText(item).toLocaleLowerCase().includes(term))
      : source
  })
  const pageCount = computed(() => Math.max(1, Math.ceil(filteredItems.value.length / pageSize)))
  const pageItems = computed(() => {
    const start = (page.value - 1) * pageSize
    return filteredItems.value.slice(start, start + pageSize)
  })

  watch(query, () => {
    page.value = 1
  })
  watch(pageCount, (count) => {
    if (page.value > count) page.value = count
  })

  function previousPage() {
    page.value = Math.max(1, page.value - 1)
  }

  function nextPage() {
    page.value = Math.min(pageCount.value, page.value + 1)
  }

  return { query, page, pageCount, filteredItems, pageItems, previousPage, nextPage }
}
