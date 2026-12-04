<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed, watch } from 'vue'
import { RouterView, useRoute } from 'vue-router'
import HeaderComponent from './components/HeaderComponent.vue'
import NavigationSidebar from './components/NavigationSidebar.vue'
import BottomNavBar from './components/BottomNavBar.vue'
import ToastContainer from './components/ToastContainer.vue'
import toastService from './services/toastService'
import { useAuthStore } from './stores/auth'
import { useThemeStore } from './stores/theme'

const toastRef = ref<any>(null)
const authStore = useAuthStore()
const themeStore = useThemeStore()
const route = useRoute()

const isMobile = ref(typeof window !== 'undefined' ? window.innerWidth < 1024 : false)

const updateIsMobile = () => {
  isMobile.value = window.innerWidth < 1024
}

// Safer route checking
const isAdminRoute = ref(false)
watch(() => route.path, (newPath) => {
  isAdminRoute.value = newPath?.startsWith('/admin') || false
}, { immediate: true })

const globalPadding = computed(() => {
  const isDocked = false;
  const isAuth = authStore.isAuthenticated
  const hideNav = isAdminRoute.value
  
  return {
    paddingLeft: (isAuth && !isMobile.value && !hideNav) ? '80px' : '0',
    paddingBottom: (isAuth && isMobile.value && !hideNav) ? '64px' : (isDocked ? '110px' : '0')
  }
})

onMounted(() => {
  themeStore.applyTheme()
  if (toastRef.value) {
    toastService.register(toastRef.value.addToast)
  }
  window.addEventListener('resize', updateIsMobile)
})

onUnmounted(() => {
  window.removeEventListener('resize', updateIsMobile)
})
</script>

<template>
  <div 
    class="min-h-screen flex flex-col bg-[var(--bg-color)] text-[var(--text-color)]"
    :style="globalPadding"
  >
    <HeaderComponent v-show="!isAdminRoute" />
    <NavigationSidebar v-show="!isAdminRoute" />
    <BottomNavBar v-show="!isAdminRoute" />
    <ToastContainer ref="toastRef" />
    <main class="app-container flex-1 flex flex-col min-h-0">
      <RouterView />
    </main>
  </div>
</template>

<style>
/* Global Animations */
@keyframes fade-in {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
.animate-in {
  animation: fade-in 0.4s ease-out forwards;
}

.app-container {
  display: flex;
  flex-direction: column;
}

/* Transitions */
.fade-enter-active, .fade-leave-active { transition: opacity 0.2s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
