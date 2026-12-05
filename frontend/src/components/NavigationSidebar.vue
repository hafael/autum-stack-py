<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useI18n } from '@/i18n'

const auth = useAuthStore()
const { t } = useI18n()
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
</script>

<template>
  <aside v-if="auth.isAuthenticated" class="hidden lg:flex flex-col w-20 bg-[var(--sidebar-bg)] border-r border-[var(--border-color)] fixed left-0 top-0 bottom-0 z-[250] py-4 items-center shadow-sm transition-colors duration-200">
    <RouterLink to="/dashboard" class="mb-8 p-1 hover:scale-110 transition-transform duration-300">
      <div class="w-10 h-10 rounded-xl bg-blue-600 text-white flex items-center justify-center font-black text-base shadow-sm">
        {{ projectName.substring(0, 1).toUpperCase() }}
      </div>
    </RouterLink>

    <nav class="w-full flex flex-col">
      <!-- 1. Dashboard -->
      <RouterLink to="/dashboard" v-slot="{ isActive }" class="w-full">
        <div :class="['flex flex-col items-center justify-center py-4 w-full transition-all duration-300 border-l-4',
                      isActive ? 'bg-[var(--nav-active-bg)] text-blue-600 dark:text-blue-400 border-blue-600' : 'text-[var(--text-muted)] hover:text-[var(--text-color)] hover:bg-[var(--bg-color)] border-transparent']">
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"></path></svg>
          <span class="text-[9px] font-bold uppercase tracking-tight mt-1">{{ t('nav.home') }}</span>
        </div>
      </RouterLink>

      <!-- 2. Perfil -->
      <RouterLink to="/profile" v-slot="{ isActive }" class="w-full">
        <div :class="['flex flex-col items-center justify-center py-4 w-full transition-all duration-300 border-l-4',
                      isActive ? 'bg-[var(--nav-active-bg)] text-blue-600 dark:text-blue-400 border-blue-600' : 'text-[var(--text-muted)] hover:text-[var(--text-color)] hover:bg-[var(--bg-color)] border-transparent']">
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path></svg>
          <span class="text-[9px] font-bold uppercase tracking-tight mt-1">{{ t('nav.profile') }}</span>
        </div>
      </RouterLink>

      <!-- 3. Admin (se admin) -->
      <RouterLink v-if="auth.isAdmin" to="/admin" v-slot="{ isActive }" class="w-full">
        <div :class="['flex flex-col items-center justify-center py-4 w-full transition-all duration-300 border-l-4',
                      isActive ? 'bg-[var(--nav-active-bg)] text-blue-600 dark:text-blue-400 border-blue-600' : 'text-[var(--text-muted)] hover:text-[var(--text-color)] hover:bg-[var(--bg-color)] border-transparent']">
          <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"></path><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"></path></svg>
          <span class="text-[9px] font-bold uppercase tracking-tight mt-1">{{ t('nav.admin') }}</span>
        </div>
      </RouterLink>
    </nav>
  </aside>
</template>
