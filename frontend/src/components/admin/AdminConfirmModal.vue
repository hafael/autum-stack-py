<script setup lang="ts">
import { useI18n } from '../../i18n'

const { t } = useI18n()

defineProps<{
  show: boolean
  title: string
  message: string
  confirmText?: string
  cancelText?: string
  variant?: 'primary' | 'danger' | 'warning'
}>()

const emit = defineEmits(['confirm', 'cancel'])
</script>

<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="show" class="fixed inset-0 z-[500] flex items-center justify-center p-6 bg-black/70 backdrop-blur-md" @click.self="emit('cancel')">
        <div 
          class="w-full max-w-sm p-8 rounded-3xl border border-white/10 shadow-2xl bg-surface relative overflow-hidden group"
        >
          <!-- Background Decor -->
          <div class="absolute -right-12 -top-12 w-32 h-32 bg-primary/10 rounded-full blur-3xl group-hover:bg-primary/20 transition-colors"></div>
          
          <div class="relative z-10 text-center space-y-6">
            <div class="inline-flex items-center justify-center w-20 h-20 rounded-full bg-black/40 border border-white/5 text-4xl mb-2">
              <span v-if="variant === 'danger'">⚠️</span>
              <span v-else-if="variant === 'warning'">⚡</span>
              <span v-else>🛡️</span>
            </div>
            
            <div class="space-y-2">
              <h3 class="text-2xl font-black uppercase italic tracking-tighter text-white">
                {{ title }}
              </h3>
              <p class="text-xs font-bold text-gray-400 leading-relaxed uppercase tracking-widest px-4">
                {{ message }}
              </p>
            </div>

            <div class="grid grid-cols-2 gap-4 pt-4">
              <button 
                @click="emit('cancel')"
                class="p-4 rounded-2xl border border-white/10 text-[10px] font-black uppercase tracking-widest text-gray-500 hover:text-white hover:bg-white/5 active:scale-95 transition-all"
              >
                {{ cancelText || t('common.cancel') }}
              </button>
              <button 
                @click="emit('confirm')"
                :class="[
                  'p-4 rounded-2xl text-[10px] font-black uppercase tracking-widest shadow-xl hover:scale-105 active:scale-95 transition-all',
                  variant === 'danger' ? 'bg-red-600 text-white shadow-red-900/20' : 'bg-primary text-white shadow-primary/20'
                ]"
              >
                {{ confirmText || t('common.confirm') }}
              </button>
            </div>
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
