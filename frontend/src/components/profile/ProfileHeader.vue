<script setup lang="ts">
import { useI18n } from '../../i18n'

const { t } = useI18n()

defineProps<{
  profile: any;
  apiUrl: string;
}>()

defineEmits(['avatar-upload'])
</script>

<template>
  <header class="flex flex-col sm:flex-row items-center gap-6 bg-[var(--card-bg)] p-8 rounded-3xl border border-[var(--border-color)] shadow-sm transition-colors duration-200">
    <div class="relative group cursor-pointer" :title="t('profile.header.changePhotoTitle')">
      <div class="w-24 h-24 sm:w-28 sm:h-28 rounded-2xl bg-blue-50 dark:bg-blue-900/20 border-2 border-blue-200 dark:border-blue-900/40 overflow-hidden group-hover:border-blue-500 transition-colors">
        <img v-if="profile?.avatar_url" :src="profile.avatar_url.startsWith('http') ? profile.avatar_url : `${apiUrl}${profile.avatar_url}`" class="w-full h-full object-cover" />
        <div v-else class="w-full h-full flex items-center justify-center text-3xl font-bold uppercase text-blue-600 dark:text-blue-400">
          {{ profile?.username?.charAt(0) }}
        </div>
      </div>
      
      <!-- Camera Icon -->
      <div class="absolute -bottom-2 -right-2 w-10 h-10 bg-[var(--surface-color)] text-[var(--text-color)] rounded-xl border border-[var(--border-color)] flex items-center justify-center shadow-lg group-hover:scale-110 transition-transform">
        <svg xmlns="http://www.w3.org/2000/svg" class="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z" />
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 13a3 3 0 11-6 0 3 3 0 016 0z" />
        </svg>
      </div>

      <input type="file" @change="$emit('avatar-upload', $event)" accept="image/*" class="absolute inset-0 opacity-0 cursor-pointer" />
    </div>
    
    <div class="text-center sm:text-left">
      <h2 class="text-3xl font-extrabold text-[var(--text-color)] tracking-tight">{{ profile?.username }}</h2>
      <p class="text-sm font-semibold text-blue-600 dark:text-blue-400 uppercase tracking-widest mt-1">{{ profile?.full_name || t('profile.header.platformMember') }}</p>
      <div class="flex items-center gap-4 mt-4 justify-center sm:justify-start">
        <div class="flex items-center gap-1.5 text-[var(--text-muted)]">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"></path></svg>
          <span class="text-xs font-medium">{{ profile?.email }}</span>
        </div>
      </div>
    </div>
  </header>
</template>
