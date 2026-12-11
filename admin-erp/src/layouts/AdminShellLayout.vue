<script setup>
import { ref } from 'vue'
import AppSidebar from '@/components/layout/AppSidebar.vue'
import AppTopbar from '@/components/layout/AppTopbar.vue'

const mobileNavOpen = ref(false)
</script>

<template>
  <div class="min-h-screen bg-af-bg-app text-af-text-primary">
    <AppSidebar :is-open="mobileNavOpen" @close="mobileNavOpen = false" />
    <div class="min-h-screen min-w-0 lg:pl-72">
      <AppTopbar @toggle-menu="mobileNavOpen = !mobileNavOpen" />
      <main class="mx-auto w-full max-w-[1800px] px-4 py-5 sm:px-6 lg:px-8 lg:py-5">
        <RouterView />
      </main>
    </div>
  </div>
</template>
