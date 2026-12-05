<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink } from 'vue-router'
import { authApi } from '../services/api'
import { useI18n } from '../i18n'
import BaseButton from '../components/ui/BaseButton.vue'
import BaseInput from '../components/ui/BaseInput.vue'

const { t } = useI18n()

const email = ref('')
const message = ref('')
const isError = ref(false)
const isLoading = ref(false)

const handleForgotPassword = async () => {
  isLoading.value = true
  message.value = ''
  isError.value = false

  try {
    const response = await authApi.forgotPassword(email.value)
    message.value = response.data.message
    isError.value = false
  } catch (error: any) {
    message.value = error.response?.data?.detail || t('auth.forgotPassword.errorFallback')
    isError.value = true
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
        <h2 class="text-3xl font-extrabold text-[var(--text-color)] tracking-tight">{{ t('auth.forgotPassword.title') }}</h2>
        <p class="text-[var(--text-muted)] mt-2 text-center">{{ t('auth.forgotPassword.subtitle') }}</p>
      </div>
      
      <div v-if="message" :class="['mb-6 p-4 border text-sm rounded-xl font-medium leading-relaxed', 
           isError ? 'bg-red-50 dark:bg-red-900/10 border-red-100 dark:border-red-900/30 text-red-600 dark:text-red-400' : 'bg-green-50 dark:bg-green-900/10 border-green-100 dark:border-green-900/30 text-green-600 dark:text-green-400']">
        {{ message }}
      </div>

      <form v-if="!message || isError" @submit.prevent="handleForgotPassword" class="space-y-6">
        <BaseInput 
          :label="t('auth.forgotPassword.emailLabel')"
          type="email"
          v-model="email"
          :placeholder="t('auth.forgotPassword.emailPlaceholder')"
          required
        />

        <BaseButton type="submit" block size="lg" :loading="isLoading">
          {{ t('auth.forgotPassword.submit') }}
        </BaseButton>
      </form>

      <div class="mt-10 pt-10 border-t border-[var(--border-color)] text-center">
        <RouterLink to="/login" class="text-blue-600 dark:text-blue-400 font-bold hover:underline">
          {{ t('auth.forgotPassword.backToLogin') }}
        </RouterLink>
      </div>

      <RouterLink to="/" class="block mt-6 text-center text-[var(--text-muted)] text-xs hover:text-[var(--text-color)] font-medium transition-colors">
        {{ t('common.backToHome') }}
      </RouterLink>
    </div>
  </div>
</template>
