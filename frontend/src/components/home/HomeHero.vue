<script setup lang="ts">
import { useAuthStore } from '../../stores/auth'
import { useI18n } from '../../i18n'

const auth = useAuthStore()
const { t } = useI18n()
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
</script>

<template>
  <section class="relative min-h-[85vh] flex flex-col justify-center items-center px-4 py-20 text-center overflow-hidden">
    <!-- Subtle Background Element -->
    <div class="absolute top-0 left-1/2 -translate-x-1/2 w-full max-w-7xl h-full opacity-[0.03] pointer-events-none">
      <svg viewBox="0 0 100 100" preserveAspectRatio="none" class="w-full h-full fill-blue-600">
        <circle cx="50" cy="50" r="40" />
      </svg>
    </div>

    <div class="relative z-10 w-full max-w-5xl mx-auto flex flex-col items-center">
      <!-- Badge -->
      <div class="bg-blue-50 dark:bg-blue-950 text-blue-700 dark:text-blue-300 px-4 py-1.5 rounded-full text-sm font-bold mb-8 animate-fade-in shadow-sm border border-blue-100 dark:border-blue-900">
        {{ t('home.hero.badge', { projectName }) }}
      </div>

      <h1 class="text-5xl md:text-7xl font-extrabold mb-8 text-[var(--text-color)] tracking-tight leading-[1.1]">
        {{ t('home.hero.titleLine1') }} <br class="hidden md:block" />
        <span class="text-blue-600">{{ t('home.hero.titleHighlight') }}</span>
      </h1>

      <p class="text-xl md:text-2xl text-[var(--text-muted)] max-w-3xl mx-auto font-medium mb-12 leading-relaxed">
        {{ t('home.hero.subtitle') }}
      </p>

      <!-- CTA Principal -->
      <div class="flex flex-col sm:flex-row gap-4 w-full max-w-lg">
        <template v-if="!auth.isAuthenticated">
          <RouterLink to="/register" class="flex-1 bg-blue-600 text-white p-5 rounded-2xl font-bold text-lg hover:bg-blue-700 transition-all hover:shadow-xl hover:shadow-blue-500/20 active:scale-95 text-center">
            {{ t('home.hero.createAccount') }}
          </RouterLink>
          <RouterLink to="/login" class="flex-1 bg-[var(--surface-color)] text-[var(--text-color)] p-5 border border-[var(--border-color)] rounded-2xl font-bold text-lg hover:bg-[var(--bg-color)] transition-all active:scale-95 text-center">
            {{ t('home.hero.accessAccount') }}
          </RouterLink>
        </template>

        <template v-else>
          <RouterLink to="/dashboard" class="flex-1 bg-blue-600 text-white p-5 rounded-2xl font-bold text-lg hover:bg-blue-700 transition-all hover:shadow-xl hover:shadow-blue-500/20 active:scale-95 text-center">
            {{ t('home.hero.goToDashboard') }}
          </RouterLink>
        </template>
      </div>

      <!-- Stack Indicator -->
      <div class="mt-20 flex flex-col items-center opacity-50">
        <span class="text-xs font-bold uppercase tracking-[0.2em] mb-4 text-[var(--text-muted)]">{{ t('home.hero.techStack') }}</span>
        <div class="flex flex-wrap justify-center gap-8 items-center">
          <span class="text-lg font-black tracking-tighter">FASTAPI</span>
          <span class="text-lg font-black tracking-tighter">VUE 3 + PINIA</span>
          <span class="text-lg font-black tracking-tighter">POSTGRESQL</span>
          <span class="text-lg font-black tracking-tighter">DOCKER + NGINX</span>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
@keyframes fade-in { from { opacity: 0; transform: translateY(-10px); } to { opacity: 1; transform: translateY(0); } }
.animate-fade-in { animation: fade-in 0.6s ease-out; }
</style>
