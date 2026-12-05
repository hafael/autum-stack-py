<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useI18n } from '../i18n'

const { locale, setLocale, availableLocales, t } = useI18n()
const isOpen = ref(false)
const selectorRef = ref<HTMLElement | null>(null)

const currentOption = computed(
  () => availableLocales.find((opt) => opt.code === locale.value) || availableLocales[0]
)

const selectLocale = (code: string) => {
  setLocale(code)
  isOpen.value = false
}

const handleClickOutside = (event: MouseEvent) => {
  if (selectorRef.value && !selectorRef.value.contains(event.target as Node)) {
    isOpen.value = false
  }
}

onMounted(() => {
  window.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  window.removeEventListener('click', handleClickOutside)
})
</script>

<template>
  <div class="relative" ref="selectorRef">
    <button
      type="button"
      @click.stop="isOpen = !isOpen"
      class="flex items-center gap-1.5 px-2.5 py-2 rounded-lg text-sm font-medium text-[var(--text-muted)] hover:text-[var(--text-color)] hover:bg-[var(--bg-color)] transition-colors"
      :title="t('common.selectLanguage')"
      :aria-label="t('common.selectLanguage')"
      :aria-expanded="isOpen"
    >
      <svg class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9"></path>
      </svg>
      <span class="hidden sm:inline text-xs font-semibold">{{ currentOption?.name }}</span>
      <span class="sm:hidden text-xs font-semibold uppercase">{{ currentOption?.code }}</span>
      <svg class="w-3.5 h-3.5 transition-transform duration-200" :class="{ 'rotate-180': isOpen }" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7"></path>
      </svg>
    </button>

    <Transition name="slide-up">
      <div
        v-if="isOpen"
        class="absolute right-0 mt-2 w-44 bg-[var(--surface-color)] border border-[var(--border-color)] rounded-xl shadow-lg overflow-hidden z-[220] p-1"
      >
        <button
          v-for="opt in availableLocales"
          :key="opt.code"
          type="button"
          @click="selectLocale(opt.code)"
          class="w-full text-left px-3 py-2 text-sm rounded-lg transition-colors flex items-center justify-between"
          :class="locale === opt.code ? 'bg-blue-50 dark:bg-blue-900/20 text-blue-600 dark:text-blue-400 font-semibold' : 'text-[var(--text-color)] hover:bg-[var(--bg-color)]'"
        >
          <span>{{ opt.name }}</span>
          <svg v-if="locale === opt.code" class="w-4 h-4 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7"></path>
          </svg>
        </button>
      </div>
    </Transition>
  </div>
</template>

<style scoped>
.slide-up-enter-active, .slide-up-leave-active { transition: all 0.15s ease-out; }
.slide-up-enter-from, .slide-up-leave-to { opacity: 0; transform: translateY(6px); }
</style>
