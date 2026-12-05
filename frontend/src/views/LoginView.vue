<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useI18n } from '../i18n'
import BaseButton from '../components/ui/BaseButton.vue'
import BaseInput from '../components/ui/BaseInput.vue'

const router = useRouter()
const auth = useAuthStore()
const { t } = useI18n()

const username = ref('')
const password = ref('')
const rememberMe = ref(false)
const errorMessage = ref('')
const isLoading = ref(false)
const projectName = import.meta.env.VITE_PROJECT_NAME || 'Autum App'

const handleLogin = async () => {
  isLoading.value = true
  errorMessage.value = ''
  try {
    await auth.login({
      username: username.value,
      password: password.value,
      remember: rememberMe.value
    })
    router.push('/dashboard')
  } catch (error: any) {
    errorMessage.value = error.response?.data?.detail || t('auth.login.errorFallback')
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <div class="min-h-full flex items-center justify-center p-6 bg-[var(--bg-color)] transition-colors duration-200">
    <div class="w-full max-w-md bg-[var(--card-bg)] p-10 rounded-3xl border border-[var(--border-color)] shadow-xl">
      <div class="flex flex-col items-center mb-10">
        <div class="bg-white p-3 rounded-2xl mb-4 shadow-xl shadow-gray-100 border border-gray-100">
          <img src="@/assets/images/autum-logo-color.png" alt="Autum Logo" class="w-8 h-8 object-contain" />
        </div>
        <h2 class="text-3xl font-extrabold text-[var(--text-color)] tracking-tight">{{ t('auth.login.title') }}</h2>
        <p class="text-[var(--text-muted)] mt-2">{{ t('auth.login.subtitle', { projectName }) }}</p>
      </div>
      
      <div v-if="errorMessage" class="mb-6 p-4 bg-red-50 dark:bg-red-900/10 border border-red-100 dark:border-red-900/30 text-red-600 dark:text-red-400 text-sm rounded-xl font-medium">
        {{ errorMessage }}
      </div>

      <form @submit.prevent="handleLogin" class="space-y-6">
        <BaseInput 
          :label="t('auth.login.usernameLabel')"
          v-model="username"
          :placeholder="t('auth.login.usernamePlaceholder')"
          required
        />

        <BaseInput 
          :label="t('auth.login.passwordLabel')"
          type="password"
          v-model="password"
          placeholder="********"
          required
        />

        <div class="flex items-center justify-between">
          <div class="flex items-center gap-2 cursor-pointer group" @click="rememberMe = !rememberMe">
            <div :class="['w-5 h-5 rounded-md border-2 transition-all flex items-center justify-center', 
                  rememberMe ? 'bg-blue-600 border-blue-600' : 'border-[var(--border-color)] group-hover:border-blue-400']">
              <svg v-if="rememberMe" xmlns="http://www.w3.org/2000/svg" class="w-3.5 h-3.5 text-white" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>
            </div>
            <span class="text-sm font-medium text-[var(--text-muted)] group-hover:text-[var(--text-color)] transition-colors">{{ t('auth.login.rememberMe') }}</span>
          </div>
          
          <RouterLink to="/forgot-password" class="text-sm font-semibold text-blue-600 dark:text-blue-400 hover:text-blue-700">
            {{ t('auth.login.forgotPassword') }}
          </RouterLink>
        </div>

        <BaseButton type="submit" block size="lg" :loading="isLoading">
          {{ t('auth.login.submit') }}
        </BaseButton>
      </form>

      <div class="mt-10 pt-10 border-t border-[var(--border-color)] text-center">
        <p class="text-[var(--text-muted)] text-sm font-medium">
          {{ t('auth.login.noAccount') }} 
          <RouterLink to="/register" class="text-blue-600 dark:text-blue-400 font-bold hover:underline ml-1">{{ t('auth.login.createNow') }}</RouterLink>
        </p>
      </div>

      <RouterLink to="/" class="block mt-6 text-center text-[var(--text-muted)] text-xs hover:text-[var(--text-color)] font-medium transition-colors">
        {{ t('common.backToHome') }}
      </RouterLink>
    </div>
  </div>
</template>
