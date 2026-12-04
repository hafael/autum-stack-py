<script setup lang="ts">
interface Props {
  modelValue: string | number
  label?: string
  type?: string
  placeholder?: string
  required?: boolean
  disabled?: boolean
  error?: string
}

defineProps<Props>()
defineEmits(['update:modelValue'])
</script>

<template>
  <div class="space-y-2 w-full">
    <label v-if="label" class="block text-xs font-bold uppercase text-gray-400 tracking-widest px-1">
      {{ label }}
    </label>
    <input
      :value="modelValue"
      @input="$emit('update:modelValue', ($event.target as HTMLInputElement).value)"
      :type="type"
      :placeholder="placeholder"
      :required="required"
      :disabled="disabled"
      class="w-full p-4 bg-[var(--input-bg)] border border-[var(--border-color)] rounded-2xl text-sm text-[var(--text-color)] outline-none focus:border-blue-500 focus:ring-4 focus:ring-blue-500/5 transition-all placeholder:text-[var(--text-muted)] disabled:opacity-50 disabled:cursor-not-allowed"
      :class="{ 'border-red-500 focus:ring-red-500/5 focus:border-red-500': error }"
    />
    <p v-if="error" class="text-[10px] font-bold text-red-600 px-1 uppercase tracking-tight">{{ error }}</p>
  </div>
</template>
