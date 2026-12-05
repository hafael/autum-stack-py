<script setup lang="ts">
import { useI18n } from '../i18n'

const { t } = useI18n()
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-color)] py-16 px-6">
    <div class="max-w-3xl mx-auto space-y-8">
      <h1 class="text-4xl font-extrabold text-[var(--text-color)] tracking-tight">{{ t('pages.help.title') }}</h1>
      <p class="text-base text-[var(--text-muted)] leading-relaxed">
        {{ t('pages.help.description', { projectName }) }}
      </p>
      <div class="space-y-4">
        <div class="bg-[var(--card-bg)] p-6 rounded-2xl border border-[var(--border-color)]">
          <h3 class="font-bold text-[var(--text-color)] mb-1">{{ t('pages.help.authTitle') }}</h3>
          <p class="text-sm text-[var(--text-muted)]">{{ t('pages.help.authDesc') }}</p>
        </div>
        <div class="bg-[var(--card-bg)] p-6 rounded-2xl border border-[var(--border-color)]">
          <h3 class="font-bold text-[var(--text-color)] mb-1">{{ t('pages.help.apiDocsTitle') }}</h3>
          <p class="text-sm text-[var(--text-muted)]">{{ t('pages.help.apiDocsDesc') }}</p>
        </div>
      </div>
    </div>
  </div>
</template>
