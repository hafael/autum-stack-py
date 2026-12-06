<script setup lang="ts">
import { ref } from 'vue'

export interface Toast {
  id: number
  message: string
  type: 'success' | 'error' | 'info'
}

const toasts = ref<Toast[]>([])
let counter = 0

const addToast = (message: string, type: Toast['type'] = 'info') => {
  const id = ++counter
  toasts.value.push({ id, message, type })
  setTimeout(() => {
    removeToast(id)
  }, 3000)
}

const removeToast = (id: number) => {
  toasts.value = toasts.value.filter(t => t.id !== id)
}

defineExpose({ addToast })
</script>

<template>
  <div class="fixed top-20 left-1/2 -translate-x-1/2 z-[400] flex flex-col gap-2 w-full max-w-xs pointer-events-none px-4">
    <TransitionGroup name="toast">
      <div v-for="toast in toasts" :key="toast.id" 
           :class="[
             'p-4 rounded-xl border-2 shadow-2xl backdrop-blur-md flex items-center gap-3 pointer-events-auto',
             toast.type === 'success' ? 'bg-green-500/20 border-green-500 text-green-400' :
             toast.type === 'error' ? 'bg-red-500/20 border-red-500 text-red-400' :
             'bg-primary/20 border-primary text-primary'
           ]">
        <div class="text-lg">
           <span v-if="toast.type === 'success'">✅</span>
           <span v-else-if="toast.type === 'error'">❌</span>
           <span v-else>💡</span>
        </div>
        <p class="text-[10px] font-black uppercase tracking-widest leading-tight">{{ toast.message }}</p>
      </div>
    </TransitionGroup>
  </div>
</template>

<style scoped>
.toast-enter-active, .toast-leave-active { transition: all 0.4s cubic-bezier(0.34, 1.56, 0.64, 1); }
.toast-enter-from { opacity: 0; transform: translateY(-20px) scale(0.8); }
.toast-leave-to { opacity: 0; transform: translateY(-10px) scale(0.9); }
</style>
