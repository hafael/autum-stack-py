<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../../services/api'
import { useAuthStore } from '../../stores/auth'
import { useI18n } from '../../i18n'
import BaseButton from '../../components/ui/BaseButton.vue'

const auth = useAuthStore()
const router = useRouter()
const { t } = useI18n()
const stats = ref({
  totalUsers: 0,
  activeUsers7d: 0,
  totalApiKeys: 0
})

onMounted(async () => {
  try {
    if (auth.isSuperAdmin) {
      const response = await api.get('/admin/users/metrics')
      stats.value.totalUsers = response.data.total_users
      stats.value.activeUsers7d = response.data.active_users_7d
      stats.value.totalApiKeys = response.data.total_api_keys
    }
  } catch (error) {
    console.error('Erro ao carregar estatísticas:', error)
  }
})
</script>

<template>
  <div class="space-y-10 animate-in">
    <!-- Header -->
    <header>
      <h1 class="text-3xl font-extrabold text-[var(--text-color)] tracking-tight">{{ t('admin.dashboard.title') }}</h1>
      <p class="text-[var(--text-muted)] mt-1 font-medium text-sm">{{ t('admin.dashboard.subtitle') }}</p>
    </header>

    <!-- Stats Cards -->
    <div v-if="auth.isSuperAdmin" class="grid grid-cols-1 md:grid-cols-3 gap-6">
      <div class="bg-[var(--card-bg)] p-8 rounded-3xl border border-[var(--border-color)] shadow-sm group hover:border-blue-400 transition-all">
        <div class="flex items-center gap-3 mb-6">
          <div class="w-10 h-10 bg-blue-500/10 text-blue-600 rounded-xl flex items-center justify-center">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z"></path></svg>
          </div>
          <span class="text-[10px] font-black uppercase text-[var(--text-muted)] tracking-[0.2em]">{{ t('admin.dashboard.totalUsers') }}</span>
        </div>
        <p class="text-5xl font-black text-[var(--text-color)] tracking-tighter">{{ stats.totalUsers }}</p>
      </div>

      <div class="bg-[var(--card-bg)] p-8 rounded-3xl border border-[var(--border-color)] shadow-sm group hover:border-green-400 transition-all">
        <div class="flex items-center gap-3 mb-6">
          <div class="w-10 h-10 bg-green-500/10 text-green-600 rounded-xl flex items-center justify-center">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
          </div>
          <span class="text-[10px] font-black uppercase text-[var(--text-muted)] tracking-[0.2em]">{{ t('admin.dashboard.active7d') }}</span>
        </div>
        <p class="text-5xl font-black text-[var(--text-color)] tracking-tighter">{{ stats.activeUsers7d }}</p>
      </div>

      <div class="bg-[var(--card-bg)] p-8 rounded-3xl border border-[var(--border-color)] shadow-sm group hover:border-purple-400 transition-all">
        <div class="flex items-center gap-3 mb-6">
          <div class="w-10 h-10 bg-purple-500/10 text-purple-600 rounded-xl flex items-center justify-center">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z"></path></svg>
          </div>
          <span class="text-[10px] font-black uppercase text-[var(--text-muted)] tracking-[0.2em]">{{ t('admin.dashboard.apiKeys') }}</span>
        </div>
        <p class="text-5xl font-black text-[var(--text-color)] tracking-tighter">{{ stats.totalApiKeys }}</p>
      </div>
    </div>

    <!-- Quick Shortcuts -->
    <div class="bg-[var(--card-bg)] p-8 rounded-3xl border border-[var(--border-color)] shadow-sm relative overflow-hidden">
      <div class="relative z-10">
        <h3 class="text-xl font-bold mb-8 text-[var(--text-color)] flex items-center gap-2">
          <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
          {{ t('admin.dashboard.shortcutsTitle') }}
        </h3>
        <div class="flex flex-wrap gap-4">
          <BaseButton v-if="auth.isSuperAdmin" @click="router.push('/admin/users')" variant="primary" size="md">
            {{ t('admin.dashboard.manageUsers') }}
          </BaseButton>
          <BaseButton @click="router.push('/dashboard')" variant="outline" size="md">
            {{ t('admin.dashboard.backToApp') }}
          </BaseButton>
        </div>
      </div>
      <div class="absolute -right-20 -bottom-20 w-64 h-64 bg-blue-600/5 rounded-full blur-3xl"></div>
    </div>
  </div>
</template>

<style scoped>
@keyframes animate-in { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
.animate-in { animation: animate-in 0.3s ease-out forwards; }
</style>
