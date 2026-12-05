<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import { useI18n } from '../i18n'
import BaseButton from '../components/ui/BaseButton.vue'
import BaseInput from '../components/ui/BaseInput.vue'

const router = useRouter()
const route = useRoute()
const auth = useAuthStore()
const { t } = useI18n()

const username = ref('')
const email = ref('')
const password = ref('')
const rememberMe = ref(false)
const inviteCode = ref('')
const errorMessage = ref('')
const isLoading = ref(false)

onMounted(() => {
  if (route.query.ref) {
    inviteCode.value = route.query.ref as string
  }
})

const handleRegister = async () => {
  const usernameRegex = /^[a-zA-Z0-9_]+$/
  if (username.value.length < 4) {
    errorMessage.value = t('auth.register.usernameMinLength')
    return
  }
  if (username.value.length > 20) {
    errorMessage.value = t('auth.register.usernameMaxLength')
    return
  }
  if (!usernameRegex.test(username.value)) {
    errorMessage.value = t('auth.register.usernameChars')
    return
  }

  isLoading.value = true
  errorMessage.value = ''
  try {
    await auth.register({
      username: username.value,
      email: email.value,
      password: password.value,
      invite_code: inviteCode.value
    })
    
    await auth.login({
      username: username.value,
      password: password.value,
      remember: rememberMe.value
    })
    router.push('/dashboard')
  } catch (error: any) {
    errorMessage.value = error.response?.data?.detail || t('auth.register.errorFallback')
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
        <h2 class="text-3xl font-extrabold text-[var(--text-color)] tracking-tight">{{ t('auth.register.title') }}</h2>
        <p class="text-[var(--text-muted)] mt-2">{{ t('auth.register.subtitle') }}</p>
      </div>

      
      <div v-if="errorMessage" class="mb-6 p-4 bg-red-50 dark:bg-red-900/10 border border-red-100 dark:border-red-900/30 text-red-600 dark:text-red-400 text-sm rounded-xl font-medium">
        {{ errorMessage }}
      </div>

      <form @submit.prevent="handleRegister" class="space-y-6">
        <BaseInput 
          :label="t('auth.register.usernameLabel')"
          v-model="username"
          :placeholder="t('auth.register.usernamePlaceholder')"
          required
        />

        <BaseInput 
          :label="t('auth.register.emailLabel')"
          type="email"
          v-model="email"
          :placeholder="t('auth.register.emailPlaceholder')"
          required
        />

        <BaseInput 
          :label="t('auth.register.passwordLabel')"
          type="password"
          v-model="password"
          :placeholder="t('auth.register.passwordPlaceholder')"
          required
        />

        <div class="flex items-center gap-2 cursor-pointer group" @click="rememberMe = !rememberMe">
          <div :class="['w-5 h-5 rounded-md border-2 transition-all flex items-center justify-center', 
                rememberMe ? 'bg-blue-600 border-blue-600' : 'border-[var(--border-color)] group-hover:border-blue-400']">
            <svg v-if="rememberMe" xmlns="http://www.w3.org/2000/svg" class="w-3.5 h-3.5 text-white" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"></polyline></svg>
          </div>
          <span class="text-sm font-medium text-[var(--text-muted)] group-hover:text-[var(--text-color)] transition-colors">{{ t('auth.register.rememberMe') }}</span>
        </div>

        <BaseButton type="submit" block size="lg" :loading="isLoading">
          {{ t('auth.register.submit') }}
        </BaseButton>
      </form>

      <div class="mt-10 pt-10 border-t border-[var(--border-color)] text-center">
        <p class="text-[var(--text-muted)] text-sm font-medium">
          {{ t('auth.register.hasAccount') }} 
          <RouterLink to="/login" class="text-blue-600 dark:text-blue-400 font-bold hover:underline ml-1">{{ t('auth.register.signIn') }}</RouterLink>
        </p>
      </div>
    </div>
  </div>
</template>
