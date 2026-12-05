<script setup lang="ts">
import { useI18n } from '../i18n'

const { t } = useI18n()
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-color)] py-16 px-6">
    <div class="max-w-3xl mx-auto space-y-8">
      <h1 class="text-4xl font-extrabold text-[var(--text-color)] tracking-tight">{{ t('pages.about.title', { projectName }) }}</h1>
      <p class="text-base text-[var(--text-muted)] leading-relaxed">
        {{ t('pages.about.description', { projectName }) }}
      </p>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-6">
        <div class="bg-[var(--card-bg)] p-6 rounded-2xl border border-[var(--border-color)]">
          <h3 class="font-bold text-[var(--text-color)] mb-2">{{ t('pages.about.backendTitle') }}</h3>
          <p class="text-sm text-[var(--text-muted)]">{{ t('pages.about.backendDesc') }}</p>
        </div>
        <div class="bg-[var(--card-bg)] p-6 rounded-2xl border border-[var(--border-color)]">
          <h3 class="font-bold text-[var(--text-color)] mb-2">{{ t('pages.about.frontendTitle') }}</h3>
          <p class="text-sm text-[var(--text-muted)]">{{ t('pages.about.frontendDesc') }}</p>
        </div>
      </div>
    </div>
  </div>
</template>
