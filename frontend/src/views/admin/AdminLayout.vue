<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { RouterView, RouterLink, useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { useThemeStore } from '@autum/stack-py-vue'
import { useI18n } from '../../i18n'

const auth = useAuthStore()
const themeStore = useThemeStore()
const { t } = useI18n()
const router = useRouter()
const route = useRoute()
const isMenuOpen = ref(false)
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'

const handleLogout = () => {
  auth.logout()
  router.push('/')
}

const toggleMenu = () => {
  isMenuOpen.value = !isMenuOpen.value
}

// Close menu when clicking outside on mobile
const handleClickOutside = (event: MouseEvent) => {
  const target = event.target as HTMLElement
  if (isMenuOpen.value && !target.closest('aside') && !target.closest('header')) {
    isMenuOpen.value = false
  }
}

onMounted(() => {
  window.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  window.removeEventListener('click', handleClickOutside)
})
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-color)] text-[var(--text-color)] flex flex-col lg:flex-row relative transition-colors duration-200">
    
    <!-- Mobile Header -->
    <header class="lg:hidden h-16 bg-[var(--surface-color)] border-b border-[var(--border-color)] px-4 flex justify-between items-center sticky top-0 z-[300] shadow-sm transition-colors duration-200">
      <RouterLink to="/" class="flex items-center gap-2">
        <div class="bg-blue-600 p-1.5 rounded-lg shadow-sm">
          <svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z"></path>
          </svg>
        </div>
        <div class="flex flex-col">
          <span class="text-sm font-black tracking-tighter text-[var(--text-color)] leading-none">{{ projectName }}</span>
          <span class="text-[9px] font-bold text-blue-600 uppercase tracking-widest leading-none mt-0.5">Admin Panel</span>
        </div>
      </RouterLink>

      <div class="flex items-center gap-2">
        <button 
          @click="themeStore.toggleTheme" 
          class="p-2 rounded-lg text-[var(--text-muted)] hover:bg-[var(--bg-color)] transition-colors"
        >
          <svg v-if="themeStore.theme === 'light'" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 18v1m9-10h1m-18 0H2m3.364-7.364l-.707-.707m12.728 12.727l-.707-.707M6.343 17.657l-.707.707M17.657 6.343l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"></path></svg>
          <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"></path></svg>
        </button>
        <button @click.stop="toggleMenu" class="p-2 text-[var(--text-muted)] hover:text-blue-600 transition-colors">
          <svg v-if="!isMenuOpen" xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
          </svg>
          <svg v-else xmlns="http://www.w3.org/2000/svg" class="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
          </svg>
        </button>
      </div>
    </header>

    <!-- Sidebar Overlay (Mobile) -->
    <Transition name="fade">
      <div v-if="isMenuOpen" class="fixed inset-0 bg-black/60 backdrop-blur-sm z-[310] lg:hidden" @click="isMenuOpen = false"></div>
    </Transition>

    <!-- Sidebar -->
    <aside 
      :class="[
        'w-72 bg-[var(--surface-color)] border-r border-[var(--border-color)] flex flex-col transition-all duration-300 shrink-0',
        isMenuOpen ? 'fixed inset-y-0 left-0 z-[320] shadow-2xl overflow-y-auto' : 'hidden lg:flex lg:sticky lg:top-0 lg:h-screen z-[200]'
      ]"
    >
      <!-- Discrete Theme Toggle (Desktop Sidebar - Absolute Position) -->
      <button 
        @click="themeStore.toggleTheme"
        class="hidden lg:flex absolute top-6 right-6 p-2 rounded-xl text-[var(--text-muted)] hover:bg-gray-100 dark:hover:bg-slate-800 hover:text-blue-600 transition-all z-[210]"
        :title="t('common.toggleThemeShort')"
      >
        <svg v-if="themeStore.theme === 'light'" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 18v1m9-10h1m-18 0H2m3.364-7.364l-.707-.707m12.728 12.727l-.707-.707M6.343 17.657l-.707.707M17.657 6.343l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"></path></svg>
        <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"></path></svg>
      </button>

      <!-- Sidebar Header -->
      <div class="px-8 py-10">
        <RouterLink to="/" class="flex items-center gap-3 group min-w-0">
          <div class="w-10 h-10 rounded-xl bg-blue-600 text-white flex items-center justify-center font-black text-base shadow-sm shrink-0">
            {{ projectName.substring(0, 1).toUpperCase() }}
          </div>
          <div class="flex flex-col min-w-0">
            <span class="text-2xl font-black tracking-tighter text-[var(--text-color)] leading-tight truncate">{{ projectName }}</span>
            <span class="text-[10px] font-bold uppercase tracking-[0.3em] text-blue-600 truncate">Admin Panel</span>
          </div>
        </RouterLink>
      </div>

      <nav class="flex-1 px-4 space-y-1 overflow-y-auto custom-scrollbar">
        <div class="px-4 mb-2 text-[10px] font-black uppercase tracking-widest text-[var(--text-muted)] opacity-50">{{ t('admin.layout.navigation') }}</div>
        
        <RouterLink 
          to="/admin" @click="isMenuOpen = false" 
          class="flex items-center gap-3 px-4 py-3 rounded-2xl font-bold text-sm transition-all group"
          exact-active-class="bg-blue-600 text-white shadow-lg shadow-blue-500/20"
          :class="[route.path === '/admin' ? '' : 'text-[var(--text-muted)] hover:bg-gray-100 dark:hover:bg-slate-800 hover:text-blue-600']"
        >
          <svg class="w-5 h-5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z"></path></svg>
          {{ t('admin.layout.dashboard') }}
        </RouterLink>

        <RouterLink 
          v-if="auth.isSuperAdmin"
          to="/admin/users" @click="isMenuOpen = false" 
          class="flex items-center gap-3 px-4 py-3 rounded-2xl font-bold text-sm transition-all group"
          :class="[route.path.startsWith('/admin/users') ? 'bg-blue-600 text-white shadow-lg shadow-blue-500/20' : 'text-[var(--text-muted)] hover:bg-gray-100 dark:hover:bg-slate-800 hover:text-blue-600']"
        >
          <svg class="w-5 h-5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z"></path></svg>
          {{ t('admin.layout.users') }}
        </RouterLink>

        <div class="pt-6 pb-2 px-4 text-[10px] font-black uppercase tracking-widest text-[var(--text-muted)] opacity-50">{{ t('admin.layout.shortcuts') }}</div>

        <RouterLink 
          to="/dashboard"
          class="flex items-center gap-3 px-4 py-3 rounded-2xl font-bold text-sm text-[var(--text-muted)] hover:bg-blue-50 dark:hover:bg-blue-900/10 hover:text-blue-600 transition-all"
        >
          <svg class="w-5 h-5 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"></path></svg>
          {{ t('admin.layout.goToApp') }}
        </RouterLink>
      </nav>

      <div class="mt-auto p-6 border-t border-[var(--border-color)]">
        <div class="bg-[var(--bg-color)] p-4 rounded-2xl border border-[var(--border-color)] flex flex-col gap-4">
          <RouterLink to="/profile" class="flex items-center gap-3 group">
            <div class="w-10 h-10 rounded-xl bg-blue-600 text-white flex items-center justify-center font-black shadow-sm group-hover:scale-105 transition-transform">
                {{ auth.user?.username?.charAt(0).toUpperCase() }}
            </div>
            <div class="min-w-0">
              <p class="text-xs font-black text-[var(--text-color)] truncate group-hover:text-blue-600 transition-colors">{{ auth.user?.username }}</p>
              <p class="text-[9px] font-bold text-blue-600 uppercase tracking-widest">{{ auth.user?.role }}</p>
            </div>
          </RouterLink>
          <button @click="handleLogout" class="w-full py-2.5 rounded-xl bg-red-50 dark:bg-red-900/10 text-red-600 dark:text-red-400 hover:bg-red-100 transition-colors text-[10px] font-black uppercase tracking-widest">
            {{ t('admin.layout.logout') }}
          </button>
        </div>
      </div>
    </aside>

    <!-- Main Content -->
    <main class="flex-1 min-w-0 flex flex-col">
      <div class="flex-1 p-4 sm:p-8 lg:p-12">
          <RouterView />
      </div>
    </main>
  </div>
</template>

<style scoped>
.custom-scrollbar::-webkit-scrollbar { width: 4px; }
.custom-scrollbar::-webkit-scrollbar-track { background: transparent; }
.custom-scrollbar::-webkit-scrollbar-thumb { background: var(--border-color); border-radius: 10px; }

.fade-enter-active, .fade-leave-active { transition: opacity 0.2s ease; }
.fade-enter-from, .fade-leave-to { opacity: 0; }
</style>
