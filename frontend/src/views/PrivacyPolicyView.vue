<script setup lang="ts">
import { useI18n } from '../i18n'

const { t } = useI18n()
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-color)] py-16 px-6">
    <div class="max-w-3xl mx-auto space-y-6">
      <h1 class="text-4xl font-extrabold text-[var(--text-color)] tracking-tight">{{ t('pages.privacy.title') }}</h1>
      <p class="text-sm text-[var(--text-muted)] leading-relaxed">
        {{ t('pages.privacy.intro', { projectName }) }}
      </p>
      <div class="bg-[var(--card-bg)] p-6 rounded-2xl border border-[var(--border-color)] space-y-4 text-sm text-[var(--text-muted)] leading-relaxed">
        <p><strong>{{ t('pages.privacy.item1Label') }}</strong> {{ t('pages.privacy.item1Text') }}</p>
        <p><strong>{{ t('pages.privacy.item2Label') }}</strong> {{ t('pages.privacy.item2Text') }}</p>
        <p><strong>{{ t('pages.privacy.item3Label') }}</strong> {{ t('pages.privacy.item3Text') }}</p>
      </div>
    </div>
  </div>
</template>
