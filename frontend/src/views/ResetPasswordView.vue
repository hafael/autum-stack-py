<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter, RouterLink } from 'vue-router'
import { authApi } from '../services/api'
import BaseButton from '../components/ui/BaseButton.vue'
import BaseInput from '../components/ui/BaseInput.vue'

const route = useRoute()
const router = useRouter()

const token = ref('')
const newPassword = ref('')
const confirmPassword = ref('')
const message = ref('')
const isError = ref(false)
const isLoading = ref(false)
const isSuccess = ref(false)

onMounted(() => {
  token.value = route.query.token as string || ''
  if (!token.value) {
    message.value = 'Token de recuperação ausente ou inválido.'
    isError.value = true
  }
})

const handleResetPassword = async () => {
  if (newPassword.value !== confirmPassword.value) {
    message.value = 'As senhas não coincidem.'
    isError.value = true
    return
  }

  isLoading.value = true
  message.value = ''
  isError.value = false

  try {
    await authApi.resetPassword({
      token: token.value,
      new_password: newPassword.value
    })
    message.value = 'Senha redefinida com sucesso! Você já pode entrar.'
    isSuccess.value = true
    
    // Redirecionar após 3 segundos
    setTimeout(() => {
      router.push('/login')
    }, 3000)
  } catch (error: any) {
    message.value = error.response?.data?.detail || 'Erro ao redefinir senha. O link pode ter expirado.'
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
        <h2 class="text-3xl font-extrabold text-[var(--text-color)] tracking-tight">Nova Senha</h2>
        <p class="text-[var(--text-muted)] mt-2">Escolha sua nova senha de acesso</p>
      </div>

      
      <div v-if="message" :class="['mb-6 p-4 border text-sm rounded-xl font-medium leading-relaxed', 
           isError ? 'bg-red-50 dark:bg-red-900/10 border-red-100 dark:border-red-900/30 text-red-600 dark:text-red-400' : 'bg-green-50 dark:bg-green-900/10 border-green-100 dark:border-green-900/30 text-green-600 dark:text-green-400']">
        {{ message }}
      </div>

      <form v-if="!isSuccess && !(!token && isError)" @submit.prevent="handleResetPassword" class="space-y-6">
        <BaseInput 
          label="Nova Senha"
          type="password"
          v-model="newPassword"
          placeholder="Mínimo 8 caracteres"
          required
        />

        <BaseInput 
          label="Confirmar Senha"
          type="password"
          v-model="confirmPassword"
          placeholder="Repita a nova senha"
          required
        />

        <BaseButton type="submit" block size="lg" :loading="isLoading" :disabled="!token">
          Atualizar Senha
        </BaseButton>
      </form>

      <div class="mt-10 pt-10 border-t border-[var(--border-color)] text-center">
        <RouterLink to="/login" class="text-blue-600 dark:text-blue-400 font-bold hover:underline">
          Voltar para Login
        </RouterLink>
      </div>
    </div>
  </div>
</template>
