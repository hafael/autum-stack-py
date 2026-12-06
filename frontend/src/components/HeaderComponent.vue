<script setup lang="ts">
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useThemeStore } from '@autum/stack-py-vue'
import { useI18n } from '../i18n'
import LanguageSelector from './LanguageSelector.vue'

const auth = useAuthStore()
const themeStore = useThemeStore()
const { t } = useI18n()
const router = useRouter()
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
const showMenu = ref(false)

const logoLink = computed(() => {
  return auth.isAuthenticated ? '/dashboard' : '/'
})

const toggleMenu = () => {
  showMenu.value = !showMenu.value
}

const closeMenu = () => {
  showMenu.value = false
}

const handleClickOutside = (event: MouseEvent) => {
  const target = event.target as HTMLElement
  if (!target.closest('.user-menu-container')) {
    closeMenu()
  }
}

const navigateTo = (path: string) => {
  router.push(path)
  closeMenu()
}

const logout = () => {
  auth.logout()
  router.push('/login')
  closeMenu()
}

onMounted(() => {
  window.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  window.removeEventListener('click', handleClickOutside)
})
</script>

<template>
  <header class="h-16 px-4 sm:px-6 flex items-center justify-between sticky top-0 z-[200] w-full bg-[var(--header-bg)] border-b border-[var(--border-color)] shadow-sm transition-colors duration-200">

    <!-- Left: Brand -->
    <RouterLink :to="logoLink" class="flex items-center gap-2 group">
      <div class="w-8 h-8 rounded-lg bg-blue-600 text-white flex items-center justify-center font-black text-sm group-hover:scale-110 transition-transform">
        {{ projectName.substring(0, 1).toUpperCase() }}
      </div>
      <span class="text-xl font-black text-[var(--text-color)] tracking-tighter">{{ projectName }}</span>
    </RouterLink>

    <!-- Right: Actions -->
    <div class="flex items-center gap-4">

      <!-- Theme Toggle -->
      <button
        @click="themeStore.toggleTheme"
        class="p-2 rounded-lg text-[var(--text-muted)] hover:bg-[var(--bg-color)] transition-colors"
        :title="t('common.toggleTheme')"
      >
        <svg v-if="themeStore.theme === 'light'" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 18v1m9-10h1m-18 0H2m3.364-7.364l-.707-.707m12.728 12.727l-.707-.707M6.343 17.657l-.707.707M17.657 6.343l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z"></path></svg>
        <svg v-else-if="themeStore.theme === 'dark'" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z"></path></svg>
        <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 17L9 21h6l-.75-4M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z"></path></svg>
      </button>

      <template v-if="auth.isAuthenticated">
        <!-- User Profile Dropdown -->
        <div class="relative user-menu-container">
          <button @click.stop="toggleMenu" class="flex items-center gap-2 p-1 rounded-full hover:bg-[var(--bg-color)] transition-colors">
            <div class="w-8 h-8 rounded-full bg-blue-100 dark:bg-blue-900/30 flex items-center justify-center text-sm font-semibold text-blue-700 dark:text-blue-400">
              <img v-if="auth.user?.avatar_url" :src="auth.user.avatar_url.startsWith('http') ? auth.user.avatar_url : `${API_URL}${auth.user.avatar_url}`" class="w-full h-full object-cover rounded-full" />
              <span v-else>{{ auth.user?.username.substring(0, 1).toUpperCase() }}</span>
            </div>
            <svg class="w-4 h-4 text-[var(--text-muted)]" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
            </svg>
          </button>

          <!-- Dropdown Menu -->
          <Transition name="slide-up">
            <div v-if="showMenu" class="absolute right-0 mt-2 w-56 bg-[var(--surface-color)] border border-[var(--border-color)] rounded-xl shadow-lg overflow-hidden z-[210]">
              <div class="p-4 border-b border-[var(--border-color)]">
                <p class="text-sm font-semibold text-[var(--text-color)]">{{ auth.user?.username }}</p>
                <p class="text-xs text-[var(--text-muted)] truncate">{{ auth.user?.email }}</p>
              </div>

              <div class="p-1">
                <button @click="navigateTo('/dashboard')" class="w-full text-left px-3 py-2 text-sm text-[var(--text-color)] hover:bg-[var(--bg-color)] rounded-lg transition-all flex items-center gap-3">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"></path></svg>
                  {{ t('nav.dashboard') }}
                </button>
                <button @click="navigateTo('/profile')" class="w-full text-left px-3 py-2 text-sm text-[var(--text-color)] hover:bg-[var(--bg-color)] rounded-lg transition-all flex items-center gap-3">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path></svg>
                  {{ t('nav.profile') }}
                </button>

                <div v-if="auth.isAdmin" class="my-1 border-t border-[var(--border-color)]"></div>
                <button v-if="auth.isAdmin" @click="navigateTo('/admin')" class="w-full text-left px-3 py-2 text-sm text-blue-600 dark:text-blue-400 hover:bg-[var(--bg-color)] rounded-lg transition-all flex items-center gap-3 font-medium">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path></svg>
                  {{ t('nav.adminPanel') }}
                </button>

                <div class="my-1 border-t border-[var(--border-color)]"></div>
                <button @click="logout" class="w-full text-left px-3 py-2 text-sm text-red-600 dark:text-red-400 hover:bg-[var(--bg-color)] rounded-lg transition-all flex items-center gap-3">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"></path></svg>
                  {{ t('nav.logout') }}
                </button>
              </div>
            </div>
          </Transition>
        </div>
      </template>

      <template v-else>
        <LanguageSelector />
        <RouterLink to="/login" class="text-sm font-semibold text-blue-600 dark:text-blue-400 hover:text-blue-700 transition-colors">
          {{ t('nav.login') }}
        </RouterLink>
        <RouterLink to="/register" class="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm font-semibold hover:bg-blue-700 transition-colors">
          {{ t('nav.createAccount') }}
        </RouterLink>
      </template>

    </div>
  </header>
</template>

<style scoped>
.slide-up-enter-active, .slide-up-leave-active { transition: all 0.2s ease-out; }
.slide-up-enter-from, .slide-up-leave-to { opacity: 0; transform: translateY(10px); }
</style>
