<script setup lang="ts">
import HomeHero from '../components/home/HomeHero.vue'
import HomeFooter from '../components/home/HomeFooter.vue'
import { useI18n } from '../i18n'

const { t } = useI18n()
</script>

<template>
  <div class="min-h-screen relative overflow-x-hidden selection:bg-blue-600 selection:text-white">
    <HomeHero />

    <section class="py-24 bg-theme-surface border-theme">
      <div class="max-w-7xl mx-auto px-6 grid md:grid-cols-3 gap-12">
        <div class="flex flex-col items-center text-center">
          <div class="bg-blue-100 dark:bg-blue-900/30 p-4 rounded-2xl mb-6">
            <svg class="w-8 h-8 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
          </div>
          <h3 class="text-xl font-bold mb-3">{{ t('home.features.backendTitle') }}</h3>
          <p class="text-[var(--text-muted)] leading-relaxed">{{ t('home.features.backendDesc') }}</p>
        </div>
        <div class="flex flex-col items-center text-center">
          <div class="bg-blue-100 dark:bg-blue-900/30 p-4 rounded-2xl mb-6">
            <svg class="w-8 h-8 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 5a1 1 0 011-1h14a1 1 0 011 1v2a1 1 0 01-1 1H5a1 1 0 01-1-1V5zM4 13a1 1 0 011-1h6a1 1 0 011 1v6a1 1 0 01-1 1H5a1 1 0 01-1-1v-6zM16 13a1 1 0 011-1h2a1 1 0 011 1v6a1 1 0 01-1 1h-2a1 1 0 01-1-1v-6z"></path></svg>
          </div>
          <h3 class="text-xl font-bold mb-3">{{ t('home.features.frontendTitle') }}</h3>
          <p class="text-[var(--text-muted)] leading-relaxed">{{ t('home.features.frontendDesc') }}</p>
        </div>
        <div class="flex flex-col items-center text-center">
          <div class="bg-blue-100 dark:bg-blue-900/30 p-4 rounded-2xl mb-6">
            <svg class="w-8 h-8 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z"></path></svg>
          </div>
          <h3 class="text-xl font-bold mb-3">{{ t('home.features.infraTitle') }}</h3>
          <p class="text-[var(--text-muted)] leading-relaxed">{{ t('home.features.infraDesc') }}</p>
        </div>
      </div>
    </section>

    <HomeFooter />
  </div>
</template>
