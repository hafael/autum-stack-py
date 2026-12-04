<script setup lang="ts">
import { ref } from 'vue'

interface Option {
  label: string
  value: any
}

interface Props {
  modelValue: any
  label?: string
  options: Option[]
  placeholder?: string
  disabled?: boolean
  error?: string
}

defineProps<Props>()
defineEmits(['update:modelValue'])

const isFocused = ref(false)
</script>

<template>
  <div class="space-y-2 w-full">
    <label v-if="label" class="block text-xs font-bold uppercase text-gray-400 tracking-widest px-1">
      {{ label }}
    </label>
    <div 
      class="relative bg-[var(--input-bg)] border rounded-2xl transition-all overflow-hidden"
      :class="[
        error ? 'border-red-500 ring-4 ring-red-500/5' : (isFocused ? 'border-blue-500 ring-4 ring-blue-500/5' : 'border-[var(--border-color)]'),
        disabled ? 'opacity-50 cursor-not-allowed' : ''
      ]"
    >
      <select
        :value="modelValue"
        @change="$emit('update:modelValue', ($event.target as HTMLSelectElement).value)"
        @focus="isFocused = true"
        @blur="isFocused = false"
        :disabled="disabled"
        class="w-full p-4 pr-12 bg-transparent border-none text-sm text-[var(--text-color)] outline-none appearance-none disabled:cursor-not-allowed"
        style="mask-image: linear-gradient(to right, black 0%, black calc(100% - 3.5rem), transparent calc(100% - 2.5rem)); -webkit-mask-image: linear-gradient(to right, black 0%, black calc(100% - 3.5rem), transparent calc(100% - 2.5rem));"
      >
        <option v-if="placeholder" value="" disabled selected>{{ placeholder }}</option>
        <option v-for="opt in options" :key="opt.value" :value="opt.value">{{ opt.label }}</option>
      </select>
      <div class="absolute right-4 top-1/2 -translate-y-1/2 pointer-events-none text-gray-400">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
        </svg>
      </div>
    </div>
    <p v-if="error" class="text-[10px] font-bold text-red-600 px-1 uppercase tracking-tight">{{ error }}</p>
  </div>
</template>
