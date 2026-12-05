<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../services/api'
import { useAuthStore } from '../stores/auth'
import { useI18n } from '../i18n'
import { processImage } from '../services/imageService'
import toastService from '../services/toastService'

// Componentes de Perfil
import ProfileHeader from '../components/profile/ProfileHeader.vue'
import ProfileSettingsForm from '../components/profile/ProfileSettingsForm.vue'
import ApiKeysManager from '../components/profile/ApiKeysManager.vue'
import BaseButton from '../components/ui/BaseButton.vue'

const auth = useAuthStore()
const { t, locale, setLocale } = useI18n()
const activeTab = ref<'account' | 'api'>('account')
const isLoading = ref(true)
const isSaving = ref(false)
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const profile = ref<any>(null)
const passwordForm = ref({
  password: '',
  confirmPassword: ''
})

const fetchProfile = async () => {
  isLoading.value = true
  try {
    const response = await api.get('/auth/me')
    profile.value = {
      ...response.data,
      language: response.data.language || locale.value
    }
  } catch (error) {
    console.error('Erro ao carregar perfil:', error)
  } finally {
    isLoading.value = false
  }
}

const handleUpdateProfile = async () => {
  if (passwordForm.value.password && passwordForm.value.password !== passwordForm.value.confirmPassword) {
    toastService.error(t('profile.toast.passwordMismatch'))
    return
  }

  isSaving.value = true
  try {
    const payload = {
      username: profile.value.username,
      full_name: profile.value.full_name,
      city: profile.value.city,
      state: profile.value.state,
      language: profile.value.language,
      password: passwordForm.value.password || undefined
    }
    await api.put('/auth/me', payload)
    if (profile.value.language) {
      setLocale(profile.value.language)
    }
    toastService.success(t('profile.toast.updated'))
    passwordForm.value.password = ''
    passwordForm.value.confirmPassword = ''
    await auth.fetchUser()
  } catch (error: any) {
    toastService.error(error.response?.data?.detail || t('profile.toast.updateError'))
  } finally {
    isSaving.value = false
  }
}

const handleAvatarUpload = async (event: any) => {
  const file = event.target.files[0]
  if (!file) return

  try {
    const processedFile = await processImage(file, 500, 5)
    const formData = new FormData()
    formData.append('file', processedFile)
    
    const response = await api.post('/auth/upload-avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    profile.value.avatar_url = response.data.url
    toastService.success(t('profile.toast.avatarUpdated'))
    await auth.fetchUser()
  } catch (error: any) {
    toastService.error(error.message || t('profile.toast.uploadError'))
  }
}

onMounted(fetchProfile)
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-color)] text-[var(--text-color)] pb-20 p-6 lg:p-10 transition-colors duration-200">
    <div class="max-w-7xl mx-auto space-y-10">
      
      <!-- Standardized Header -->
      <header>
        <h1 class="text-3xl font-extrabold text-[var(--text-color)] tracking-tight">{{ t('profile.title') }}</h1>
        <p class="text-[var(--text-muted)] mt-1">{{ t('profile.subtitle') }}</p>
      </header>
      
      <ProfileHeader 
        v-if="profile"
        :profile="profile"
        :apiUrl="API_URL"
        @avatar-upload="handleAvatarUpload"
      />

      <div v-if="isLoading" class="text-center py-20 animate-pulse text-blue-600 dark:text-blue-400 font-bold uppercase tracking-widest">{{ t('profile.loading') }}</div>

      <div v-else-if="!profile" class="text-center py-20 space-y-4">
          <p class="text-[var(--text-muted)] font-medium">{{ t('profile.loadError') }}</p>
          <BaseButton variant="outline" size="sm" @click="fetchProfile">{{ t('profile.retry') }}</BaseButton>
      </div>

      <div v-else class="grid grid-cols-1 lg:grid-cols-12 gap-8">
        
        <!-- COLUNA ESQUERDA: Conteúdo Principal -->
        <div class="lg:col-span-8 order-1 space-y-6">
            <!-- Tabs Navigation -->
            <div class="flex bg-[var(--card-bg)] p-1 rounded-2xl border border-[var(--border-color)] shadow-sm self-start inline-flex">
                <button 
                    @click="activeTab = 'account'" 
                    :class="['px-6 py-2.5 rounded-xl text-sm font-bold transition-all', activeTab === 'account' ? 'bg-blue-600 text-white shadow-lg shadow-blue-500/20' : 'text-[var(--text-muted)] hover:text-[var(--text-color)]']"
                >
                    {{ t('profile.tabs.account') }}
                </button>
                <button 
                    @click="activeTab = 'api'" 
                    :class="['px-6 py-2.5 rounded-xl text-sm font-bold transition-all', activeTab === 'api' ? 'bg-blue-600 text-white shadow-lg shadow-blue-500/20' : 'text-[var(--text-muted)] hover:text-[var(--text-color)]']"
                >
                    {{ t('profile.tabs.api') }}
                </button>
            </div>

            <div class="bg-[var(--card-bg)] rounded-3xl border border-[var(--border-color)] p-6 sm:p-10 shadow-sm transition-colors duration-200 min-h-[500px]">
                <!-- Account Form Tab -->
                <div v-if="activeTab === 'account'" class="animate-in fade-in duration-300">
                    <h3 class="text-xl font-bold text-[var(--text-color)] mb-8 flex items-center gap-3">
                        <div class="w-10 h-10 bg-blue-500/10 text-blue-600 dark:text-blue-400 rounded-xl flex items-center justify-center">
                            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path>
                            </svg>
                        </div>
                        {{ t('profile.accountTitle') }}
                    </h3>
                    <ProfileSettingsForm 
                        v-model:profile="profile"
                        v-model:passwordForm="passwordForm"
                        :isSaving="isSaving"
                        @submit="handleUpdateProfile"
                    />
                </div>

                <!-- API Keys Tab -->
                <div v-if="activeTab === 'api'" class="animate-in fade-in duration-300">
                    <h3 class="text-xl font-bold text-[var(--text-color)] mb-4 flex items-center gap-3">
                        <div class="w-10 h-10 bg-blue-500/10 text-blue-600 dark:text-blue-400 rounded-xl flex items-center justify-center">
                            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z"></path>
                            </svg>
                        </div>
                        {{ t('profile.apiTitle') }}
                    </h3>
                    <p class="text-sm text-[var(--text-muted)] mb-10 leading-relaxed max-w-2xl">{{ t('profile.apiDescription') }}</p>
                    
                    <ApiKeysManager />
                </div>
            </div>
        </div>

        <!-- COLUNA DIREITA: Stats e Informações -->
        <div class="lg:col-span-4 order-2 space-y-8">
            
            <div class="bg-blue-600 rounded-3xl p-8 text-white shadow-lg shadow-blue-100 dark:shadow-none transition-colors duration-200">
                <h4 class="text-lg font-bold mb-4">{{ t('profile.summary.title') }}</h4>
                <div class="space-y-4">
                  <div class="flex justify-between items-center border-b border-white/10 pb-3">
                    <span class="text-blue-100 text-xs font-bold uppercase tracking-widest">{{ t('profile.summary.username') }}</span>
                    <span class="text-sm font-bold">{{ profile.username }}</span>
                  </div>
                  <div class="flex justify-between items-center border-b border-white/10 pb-3">
                    <span class="text-blue-100 text-xs font-bold uppercase tracking-widest">{{ t('profile.summary.location') }}</span>
                    <span class="text-sm font-bold">{{ profile.city ? `${profile.city}/${profile.state}` : t('common.notProvided') }}</span>
                  </div>
                  <div class="pt-2">
                    <span class="text-xs font-bold uppercase bg-white/20 px-2 py-1 rounded-lg">{{ t('profile.summary.roleBadge', { role: profile.role }) }}</span>
                  </div>
                </div>
            </div>

            <div class="bg-[var(--card-bg)] border border-[var(--border-color)] rounded-3xl p-8 shadow-sm transition-colors duration-200">
                <h4 class="text-sm font-bold text-[var(--text-color)] uppercase tracking-widest mb-4">{{ t('profile.securityTip.title') }}</h4>
                <p class="text-sm text-[var(--text-muted)] leading-relaxed">
                  {{ t('profile.securityTip.body') }}
                </p>
            </div>

        </div>
      </div>
    </div>
  </div>
</template>
