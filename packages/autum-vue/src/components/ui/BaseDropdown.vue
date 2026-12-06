<script setup lang="ts">
import { ref, onMounted, onUnmounted } from 'vue'
import { useI18n } from '../../i18n'

const { t } = useI18n()

interface Option {
  label: string
  value: any
}

interface OptionGroup {
  label: string
  options: Option[]
}

interface Props {
  modelValue: any
  label?: string
  options?: Option[]
  groups?: OptionGroup[]
  placeholder?: string
  disabled?: boolean
  error?: string
  align?: 'left' | 'right'
}

const props = withDefaults(defineProps<Props>(), {
  align: 'left'
})

const emit = defineEmits(['update:modelValue', 'change'])

const isOpen = ref(false)
const dropdownRef = ref<HTMLElement | null>(null)

const toggleDropdown = () => {
  if (!props.disabled) {
    isOpen.value = !isOpen.value
  }
}

const selectOption = (value: any) => {
  emit('update:modelValue', value)
  emit('change', value)
  isOpen.value = false
}

const handleClickOutside = (event: MouseEvent) => {
  if (dropdownRef.value && !dropdownRef.value.contains(event.target as Node)) {
    isOpen.value = false
  }
}

const currentLabel = () => {
  if (props.groups) {
    for (const group of props.groups) {
      const found = group.options.find(opt => opt.value === props.modelValue)
      if (found) return `${group.label}: ${found.label}`
    }
  } else if (props.options) {
    const found = props.options.find(opt => opt.value === props.modelValue)
    if (found) return found.label
  }
  return props.placeholder || t('common.selectOption')
}

onMounted(() => {
  window.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  window.removeEventListener('click', handleClickOutside)
})
</script>

<template>
  <div class="space-y-2 w-full" ref="dropdownRef">
    <label v-if="label" class="block text-xs font-bold uppercase text-gray-400 tracking-widest px-1">
      {{ label }}
    </label>
    
    <div class="relative">
      <!-- Trigger Button -->
      <button 
        type="button"
        @click.stop="toggleDropdown"
        :disabled="disabled"
        class="w-full p-4 pr-12 bg-[var(--input-bg)] !border-solid !border rounded-2xl text-sm !text-[var(--text-color)] font-normal outline-none transition-all text-left disabled:opacity-50 disabled:cursor-not-allowed"
        :class="[
          error ? '!border-red-500 ring-4 ring-red-500/5' : (isOpen ? '!border-blue-500 ring-4 ring-blue-500/5' : '!border-[var(--border-color)] hover:!border-gray-300 dark:hover:!border-slate-600')
        ]"
      >
        <span class="block truncate" :class="{ '!text-[var(--text-muted)]': !modelValue && placeholder }">
          {{ currentLabel() }}
        </span>
        <div class="absolute right-4 top-1/2 -translate-y-1/2 pointer-events-none text-gray-400">
          <svg 
            class="w-4 h-4 transition-transform duration-200" 
            :class="{ 'rotate-180': isOpen }"
            fill="none" 
            stroke="currentColor" 
            viewBox="0 0 24 24"
          >
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
          </svg>
        </div>
      </button>

      <!-- Error Message -->
      <p v-if="error" class="mt-2 text-[10px] font-bold text-red-600 px-1 uppercase tracking-tight">{{ error }}</p>

      <!-- Dropdown Menu -->
      <Transition name="slide-up">
        <div 
          v-if="isOpen" 
          class="absolute z-[150] mt-2 w-full min-w-[200px] bg-[var(--surface-color)] border border-[var(--border-color)] rounded-2xl shadow-xl overflow-hidden"
          :class="align === 'right' ? 'right-0' : 'left-0'"
        >
          <!-- Single List of Options -->
          <div v-if="options && !groups" class="p-1">
            <button 
              v-for="opt in options" 
              :key="opt.value"
              type="button"
              @click="selectOption(opt.value)"
              class="w-full text-left px-4 py-3 text-sm rounded-xl transition-colors flex items-center justify-between"
              :class="modelValue === opt.value ? 'bg-blue-50 dark:bg-blue-900/20 text-blue-600 font-bold' : 'text-[var(--text-color)] hover:bg-[var(--bg-color)]'"
            >
              {{ opt.label }}
              <svg v-if="modelValue === opt.value" class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
              </svg>
            </button>
          </div>

          <!-- Grouped Options -->
          <div v-if="groups">
            <div v-for="group in groups" :key="group.label" class="border-b last:border-0 border-[var(--border-color)]">
              <div class="px-4 py-2 bg-gray-50/50 dark:bg-slate-800/50 text-[10px] font-black uppercase tracking-widest text-[var(--text-muted)]">
                {{ group.label }}
              </div>
              <div class="p-1">
                <button 
                  v-for="opt in group.options" 
                  :key="opt.value"
                  type="button"
                  @click="selectOption(opt.value)"
                  class="w-full text-left px-4 py-2.5 text-xs rounded-lg transition-colors flex items-center justify-between"
                  :class="modelValue === opt.value ? 'bg-blue-50 dark:bg-blue-900/20 text-blue-600 font-bold' : 'text-[var(--text-color)] hover:bg-[var(--bg-color)]'"
                >
                  {{ opt.label }}
                  <svg v-if="modelValue === opt.value" class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </Transition>
    </div>
  </div>
</template>

<style scoped>
.slide-up-enter-active, .slide-up-leave-active { transition: all 0.2s ease-out; }
.slide-up-enter-from, .slide-up-leave-to { opacity: 0; transform: translateY(10px); }
</style>
