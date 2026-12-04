<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  as?: 'button' | 'a' | 'router-link'
  type?: 'button' | 'submit' | 'reset'
  variant?: 'primary' | 'secondary' | 'outline' | 'danger' | 'white' | 'ghost'
  size?: 'sm' | 'md' | 'lg' | 'square'
  disabled?: boolean
  loading?: boolean
  block?: boolean
  normalCase?: boolean
  href?: string
  to?: string | object
}

const props = withDefaults(defineProps<Props>(), {
  as: 'button',
  type: 'button',
  variant: 'primary',
  size: 'md',
  disabled: false,
  loading: false,
  block: false,
  normalCase: false
})

const variantClasses = {
  primary: 'bg-blue-600 text-white hover:bg-blue-700 shadow-lg shadow-blue-100 dark:shadow-none',
  secondary: 'bg-gray-100 dark:bg-slate-700 text-gray-700 dark:text-slate-200 hover:bg-gray-200 dark:hover:bg-slate-600',
  outline: 'bg-transparent border border-gray-200 dark:border-slate-700 text-gray-700 dark:text-slate-300 hover:bg-gray-50 dark:hover:bg-slate-800',
  danger: 'bg-red-50 dark:bg-red-900/20 text-red-600 dark:text-red-400 border border-red-100 dark:border-red-900/40 hover:bg-red-100 dark:hover:bg-red-900/30',
  white: 'bg-white dark:bg-slate-800 text-gray-700 dark:text-slate-200 border border-gray-200 dark:border-slate-700 hover:bg-gray-50 dark:hover:bg-slate-700 shadow-sm',
  dark: 'bg-[var(--text-color)] !text-[var(--bg-color)] hover:opacity-90 shadow-xl transition-all',
  ghost: 'bg-transparent text-[var(--text-color)] hover:bg-gray-100 dark:hover:bg-slate-800'
}

const sizeClasses = {
  sm: 'px-3 py-1.5 text-xs',
  square: 'w-8 h-8 text-sm p-0',
  md: 'px-6 py-2.5 text-sm',
  lg: 'px-10 py-4 text-base'
}

const classes = computed(() => [
  'inline-flex items-center justify-center font-bold rounded-xl transition-all active:scale-95 disabled:opacity-50 disabled:active:scale-100 cursor-pointer',
  props.normalCase ? '' : 'uppercase tracking-widest',
  variantClasses[props.variant],
  sizeClasses[props.size],
  props.block ? 'w-full' : ''
])
</script>

<template>
  <component 
    :is="as === 'router-link' ? 'RouterLink' : as"
    :type="as === 'button' ? type : undefined"
    :href="as === 'a' ? href : undefined"
    :to="as === 'router-link' ? to : undefined"
    :class="classes" 
    :disabled="disabled || loading"
  >
    <svg v-if="loading" class="animate-spin -ml-1 mr-3 h-4 w-4 text-current" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
      <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
      <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
    </svg>
    <slot />
  </component>
</template>
