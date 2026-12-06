<script setup lang="ts">
import { useI18n } from '../../i18n'

const { t } = useI18n()
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
const currentYear = new Date().getFullYear()
</script>

<template>
  <footer class="py-16 border-t border-[var(--border-color)]">
    <div class="max-w-7xl mx-auto px-6">
      <div class="flex flex-col md:flex-row justify-between items-start gap-12 mb-12">
        <div class="max-w-xs">
          <div class="flex items-center gap-2 mb-4">
            <div class="w-8 h-8 rounded-lg bg-blue-600 text-white flex items-center justify-center font-black text-sm">
              {{ projectName.substring(0, 1).toUpperCase() }}
            </div>
            <span class="text-xl font-bold text-[var(--text-color)] tracking-tight">{{ projectName }}</span>
          </div>
          <p class="text-sm text-[var(--text-muted)] leading-relaxed font-medium">
            {{ t('home.footer.description') }}
          </p>
        </div>

        <div class="grid grid-cols-2 sm:grid-cols-3 gap-12">
          <div class="flex flex-col gap-3">
            <h6 class="text-xs font-bold uppercase tracking-widest text-[var(--text-color)]">{{ t('home.footer.application') }}</h6>
            <RouterLink to="/dashboard" class="text-sm text-[var(--text-muted)] hover:text-blue-600 transition-colors font-medium">{{ t('nav.dashboard') }}</RouterLink>
            <RouterLink to="/profile" class="text-sm text-[var(--text-muted)] hover:text-blue-600 transition-colors font-medium">{{ t('nav.profile') }}</RouterLink>
          </div>
          <div class="flex flex-col gap-3">
            <h6 class="text-xs font-bold uppercase tracking-widest text-[var(--text-color)]">{{ t('home.footer.support') }}</h6>
            <RouterLink to="/help" class="text-sm text-[var(--text-muted)] hover:text-blue-600 transition-colors font-medium">{{ t('home.footer.help') }}</RouterLink>
            <RouterLink to="/about" class="text-sm text-[var(--text-muted)] hover:text-blue-600 transition-colors font-medium">{{ t('home.footer.about') }}</RouterLink>
          </div>
          <div class="flex flex-col gap-3">
            <h6 class="text-xs font-bold uppercase tracking-widest text-[var(--text-color)]">{{ t('home.footer.legal') }}</h6>
            <RouterLink to="/privacy" class="text-sm text-[var(--text-muted)] hover:text-blue-600 transition-colors font-medium">{{ t('home.footer.privacy') }}</RouterLink>
            <RouterLink to="/terms" class="text-sm text-[var(--text-muted)] hover:text-blue-600 transition-colors font-medium">{{ t('home.footer.terms') }}</RouterLink>
          </div>
        </div>
      </div>

      <div class="flex flex-col sm:flex-row justify-between items-center pt-8 border-t border-[var(--border-color)] gap-4">
        <p class="text-sm text-[var(--text-muted)] font-medium">
          {{ t('home.footer.copyright', { year: currentYear, projectName }) }}
        </p>
        <span class="text-xs text-[var(--text-muted)] font-bold uppercase tracking-widest">v1.0.0</span>
      </div>
    </div>
  </footer>
</template>
