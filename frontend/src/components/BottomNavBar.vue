<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useI18n } from '@/i18n'

const auth = useAuthStore()
const { t } = useI18n()
</script>

<template>
  <nav v-if="auth.isAuthenticated" class="lg:hidden fixed bottom-0 left-0 right-0 h-16 bg-[var(--surface-color)] border-t border-[var(--border-color)] z-[180] flex items-center justify-around px-6 shadow-lg transition-colors duration-200">
    <!-- 1. Dashboard -->
    <RouterLink to="/dashboard" v-slot="{ isActive }">
      <div :class="['flex flex-col items-center justify-center transition-all duration-300',
                    isActive ? 'text-blue-600 dark:text-blue-400' : 'text-[var(--text-muted)]']">
        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"></path></svg>
        <span class="text-[10px] font-bold mt-1">{{ t('nav.home') }}</span>
      </div>
    </RouterLink>

    <!-- 2. Perfil -->
    <RouterLink to="/profile" v-slot="{ isActive }">
      <div :class="['flex flex-col items-center justify-center transition-all duration-300',
                    isActive ? 'text-blue-600 dark:text-blue-400' : 'text-[var(--text-muted)]']">
        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path></svg>
        <span class="text-[10px] font-bold mt-1">{{ t('nav.profile') }}</span>
      </div>
    </RouterLink>
  </nav>
</template>
