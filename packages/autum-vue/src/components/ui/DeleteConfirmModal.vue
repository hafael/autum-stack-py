<script setup lang="ts">
import BaseButton from './BaseButton.vue'
import { useI18n } from '../../i18n'

const { t } = useI18n()

interface Props {
  show: boolean
  title: string
  message: string
  confirmText?: string
  cancelText?: string
  loading?: boolean
}

withDefaults(defineProps<Props>(), {
  loading: false
})

const emit = defineEmits(['confirm', 'cancel'])
</script>

<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="show" class="fixed inset-0 z-[600] flex items-center justify-center p-6 bg-black/80 backdrop-blur-sm" @click.self="emit('cancel')">
        <div class="w-full max-w-xs p-8 bg-[var(--surface-color)] border border-[var(--border-color)] rounded-3xl shadow-2xl text-center">
          
          <div class="bg-red-50 dark:bg-red-900/20 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6 text-red-600 dark:text-red-400">
            <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>
          </div>

          <h3 class="text-xl font-extrabold text-[var(--text-color)] tracking-tight mb-2">{{ title }}</h3>
          <p class="text-sm font-medium text-[var(--text-muted)] mb-8 leading-relaxed">{{ message }}</p>

          <div class="flex flex-col gap-3">
            <BaseButton 
              variant="danger" 
              block 
              :loading="loading"
              @click="emit('confirm')"
            >
              {{ confirmText || t('common.delete') }}
            </BaseButton>
            <BaseButton 
              variant="ghost" 
              block 
              @click="emit('cancel')"
            >
              {{ cancelText || t('common.cancel') }}
            </BaseButton>
          </div>

        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<style scoped>
.modal-enter-active, .modal-leave-active { transition: all 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.modal-enter-from, .modal-leave-to { opacity: 0; transform: scale(0.9) translateY(20px); }
</style>
