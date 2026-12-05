<script setup lang="ts">
import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'vue-router'
import { useI18n } from '@/i18n'

const auth = useAuthStore()
const router = useRouter()
const { t } = useI18n()
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-color)] py-12 px-4 sm:px-8 transition-colors duration-200">
    <div class="max-w-5xl mx-auto space-y-10">

      <!-- Header -->
      <header class="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 class="text-3xl font-extrabold text-[var(--text-color)] tracking-tight">
            {{ t('dashboard.greeting', { name: auth.user?.full_name || auth.user?.username || '' }) }}
          </h1>
          <p class="text-[var(--text-muted)] text-sm mt-1">
            {{ t('dashboard.subtitle', { projectName }) }}
          </p>
        </div>
        <button
          @click="router.push('/profile')"
          class="bg-blue-600 text-white px-5 py-2.5 rounded-xl font-bold text-sm hover:bg-blue-700 transition-colors shadow-sm"
        >
          {{ t('dashboard.manageProfile') }}
        </button>
      </header>

      <!-- Starter Cards -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div class="bg-[var(--card-bg)] p-6 rounded-3xl border border-[var(--border-color)] shadow-sm">
          <span class="text-[10px] font-black uppercase tracking-widest text-blue-600">{{ t('dashboard.accountCard') }}</span>
          <h3 class="text-lg font-bold text-[var(--text-color)] mt-2">{{ auth.user?.username }}</h3>
          <p class="text-sm text-[var(--text-muted)] mt-1 truncate">{{ auth.user?.email }}</p>
        </div>

        <div class="bg-[var(--card-bg)] p-6 rounded-3xl border border-[var(--border-color)] shadow-sm">
          <span class="text-[10px] font-black uppercase tracking-widest text-green-600">{{ t('dashboard.permissionCard') }}</span>
          <h3 class="text-lg font-bold text-[var(--text-color)] mt-2 uppercase">{{ auth.user?.role }}</h3>
          <p class="text-sm text-[var(--text-muted)] mt-1">{{ t('dashboard.jwtActive') }}</p>
        </div>

        <div class="bg-[var(--card-bg)] p-6 rounded-3xl border border-[var(--border-color)] shadow-sm">
          <span class="text-[10px] font-black uppercase tracking-widest text-purple-600">{{ t('dashboard.externalApiCard') }}</span>
          <h3 class="text-lg font-bold text-[var(--text-color)] mt-2">X-API-Key</h3>
          <p class="text-sm text-[var(--text-muted)] mt-1">{{ t('dashboard.externalApiDesc') }}</p>
        </div>
      </div>

      <!-- Boilerplate Guide Card -->
      <div class="bg-[var(--card-bg)] p-8 rounded-3xl border border-[var(--border-color)] shadow-sm space-y-4">
        <h2 class="text-xl font-bold text-[var(--text-color)]">{{ t('dashboard.startingPointTitle') }}</h2>
        <p class="text-sm text-[var(--text-muted)] leading-relaxed">
          {{ t('dashboard.startingPointDesc') }}
        </p>
      </div>

    </div>
  </div>
</template>
