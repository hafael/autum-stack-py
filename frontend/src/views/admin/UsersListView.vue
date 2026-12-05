<script setup lang="ts">
import { ref, onMounted, watch, computed } from 'vue'
import { useRouter } from 'vue-router'
import api from '../../services/api'
import toastService from '../../services/toastService'
import { useI18n } from '../../i18n'
import BaseButton from '../../components/ui/BaseButton.vue'
import BaseInput from '../../components/ui/BaseInput.vue'

const router = useRouter()
const { t, locale } = useI18n()
const users = ref<any[]>([])
const metrics = ref<any>(null)
const isLoading = ref(true)
const search = ref('')

// Pagination State
const currentPage = ref(1)
const itemsPerPage = ref(10)
const totalItems = ref(0)
const totalPages = ref(0)

const fetchMetrics = async () => {
    try {
        const res = await api.get('/admin/users/metrics')
        metrics.value = res.data
    } catch (e) {
        toastService.error(t('admin.usersList.loadMetricsError'))
    }
}

const fetchUsers = async () => {
    try {
        const params = {
            page: currentPage.value,
            size: itemsPerPage.value,
            search: search.value || undefined
        }
        const res = await api.get('/admin/users', { params })
        users.value = res.data.items
        totalItems.value = res.data.total
        totalPages.value = res.data.pages
    } catch (e) {
        toastService.error(t('admin.usersList.loadUsersError'))
    }
}

// Watchers
let searchTimeout: any = null
watch(search, () => {
    currentPage.value = 1
    if (searchTimeout) clearTimeout(searchTimeout)
    searchTimeout = setTimeout(() => {
        fetchUsers()
    }, 500)
})

watch(currentPage, () => {
    fetchUsers()
})

watch(itemsPerPage, () => {
    currentPage.value = 1
    fetchUsers()
})

const formatDate = (dateStr: string) => {
    if (!dateStr) return t('common.na')
    return new Date(dateStr).toLocaleDateString(locale.value, {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    })
}

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const displayedPages = computed(() => {
  const range = []
  const maxPages = totalPages.value
  const current = currentPage.value
  const delta = 2
  for (let i = Math.max(1, current - delta); i <= Math.min(maxPages, current + delta); i++) {
    range.push(i)
  }
  return range
})

onMounted(async () => {
    isLoading.value = true
    await Promise.all([fetchMetrics(), fetchUsers()])
    isLoading.value = false
})
</script>

<template>
  <div class="space-y-10 animate-in">
    <!-- Header -->
    <header class="flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
      <div>
        <h1 class="text-3xl font-extrabold text-[var(--text-color)] tracking-tight">{{ t('admin.usersList.title') }}</h1>
        <p class="text-[var(--text-muted)] mt-1 font-medium text-sm">{{ t('admin.usersList.subtitle') }}</p>
      </div>
    </header>

    <!-- Indicadores (KPI Cards) -->
    <section v-if="metrics" class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
      <div class="bg-[var(--card-bg)] p-6 rounded-3xl border border-[var(--border-color)] shadow-sm">
        <div class="flex items-center gap-3 mb-4">
          <div class="w-10 h-10 bg-blue-500/10 text-blue-600 rounded-xl flex items-center justify-center">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z"></path></svg>
          </div>
          <span class="text-[10px] font-black uppercase text-[var(--text-muted)] tracking-widest">{{ t('admin.usersList.totalLabel') }}</span>
        </div>
        <h3 class="text-3xl font-black text-[var(--text-color)] tracking-tighter">{{ metrics.total_users }}</h3>
        <p class="text-[10px] text-green-600 font-bold mt-1">{{ t('admin.usersList.registeredUsers') }}</p>
      </div>
      
      <div class="bg-[var(--card-bg)] p-6 rounded-3xl border border-[var(--border-color)] shadow-sm">
        <div class="flex items-center gap-3 mb-4">
          <div class="w-10 h-10 bg-green-500/10 text-green-600 rounded-xl flex items-center justify-center">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z"></path></svg>
          </div>
          <span class="text-[10px] font-black uppercase text-[var(--text-muted)] tracking-widest">{{ t('admin.usersList.active7dLabel') }}</span>
        </div>
        <h3 class="text-3xl font-black text-[var(--text-color)] tracking-tighter">{{ metrics.active_users_7d }}</h3>
        <p class="text-[10px] text-[var(--text-muted)] mt-1 font-bold">{{ t('admin.usersList.activityPercent', { percent: ((metrics.active_users_7d / (metrics.total_users || 1)) * 100).toFixed(1) }) }}</p>
      </div>

      <div class="bg-[var(--card-bg)] p-6 rounded-3xl border border-[var(--border-color)] shadow-sm">
        <div class="flex items-center gap-3 mb-4">
          <div class="w-10 h-10 bg-purple-500/10 text-purple-600 rounded-xl flex items-center justify-center">
            <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z"></path></svg>
          </div>
          <span class="text-[10px] font-black uppercase text-[var(--text-muted)] tracking-widest">{{ t('admin.usersList.apiKeysLabel') }}</span>
        </div>
        <h3 class="text-3xl font-black text-[var(--text-color)] tracking-tighter">{{ metrics.total_api_keys || 0 }}</h3>
        <p class="text-[10px] text-purple-600 font-bold mt-1">{{ t('admin.usersList.activeKeys') }}</p>
      </div>

      <div class="bg-[var(--card-bg)] p-6 rounded-3xl border border-[var(--border-color)] shadow-sm overflow-hidden">
        <p class="text-[10px] font-black uppercase text-[var(--text-muted)] tracking-widest mb-4">{{ t('admin.usersList.topCities') }}</p>
        <ul class="space-y-2">
            <li v-for="(loc, idx) in metrics.top_locations?.slice(0, 3)" :key="idx" class="flex justify-between items-center text-[10px] font-bold">
                <span class="text-[var(--text-color)] truncate max-w-[100px]">{{ loc.city }}</span>
                <span class="bg-blue-50 dark:bg-blue-900/20 text-blue-600 px-1.5 py-0.5 rounded-md">{{ loc.count }}</span>
            </li>
            <li v-if="!metrics.top_locations?.length" class="text-[10px] text-[var(--text-muted)] font-bold italic">{{ t('admin.usersList.noData') }}</li>
        </ul>
      </div>
    </section>

    <!-- User Table -->
    <section class="bg-[var(--card-bg)] rounded-3xl border border-[var(--border-color)] shadow-sm overflow-hidden transition-colors duration-200">
      <div class="p-6 border-b border-[var(--border-color)] flex flex-col sm:flex-row justify-between items-start sm:items-center gap-6">
        <h4 class="text-xs font-black uppercase tracking-widest text-[var(--text-muted)]">{{ t('admin.usersList.listTitle') }}</h4>
        
        <div class="flex items-center gap-4 w-full sm:w-auto">
          <div class="w-full sm:w-80">
            <BaseInput 
              v-model="search" 
              :placeholder="t('admin.usersList.searchPlaceholder')" 
            />
          </div>
          <div class="shrink-0 px-4 py-2 bg-[var(--bg-color)] border border-[var(--border-color)] rounded-xl text-[10px] font-black text-[var(--text-muted)] uppercase tracking-tighter">
            {{ t('admin.usersList.recordsCount', { count: totalItems }) }}
          </div>
        </div>
      </div>

      <div class="overflow-x-auto">
        <table class="w-full text-left border-collapse">
          <thead>
            <tr class="bg-gray-50/50 dark:bg-slate-800/20 text-[10px] font-black uppercase tracking-widest text-[var(--text-muted)] border-b border-[var(--border-color)]">
              <th class="p-6">{{ t('admin.usersList.columns.user') }}</th>
              <th class="p-6">{{ t('admin.usersList.columns.role') }}</th>
              <th class="p-6">{{ t('admin.usersList.columns.location') }}</th>
              <th class="p-6">{{ t('admin.usersList.columns.apiKeys') }}</th>
              <th class="p-6">{{ t('admin.usersList.columns.lastLogin') }}</th>
              <th class="p-6 text-right">{{ t('admin.usersList.columns.actions') }}</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-[var(--border-color)]">
            <tr v-if="isLoading">
              <td colspan="6" class="p-20 text-center">
                <div class="animate-spin rounded-full h-10 w-10 border-t-2 border-b-2 border-blue-600 mx-auto"></div>
              </td>
            </tr>
            <tr 
                v-for="user in users" :key="user.id" 
                class="hover:bg-gray-50/50 dark:hover:bg-blue-900/5 transition-colors group cursor-pointer"
                @click="router.push(`/admin/users/${user.id}`)"
            >
              <td class="p-6">
                <div class="flex items-center gap-4">
                  <div class="w-10 h-10 rounded-xl bg-blue-500/10 border border-blue-100 dark:border-blue-900/30 overflow-hidden shrink-0">
                    <img v-if="user.avatar_url" :src="user.avatar_url.startsWith('http') ? user.avatar_url : `${API_URL}${user.avatar_url}`" class="w-full h-full object-cover" />
                    <div v-else class="w-full h-full flex items-center justify-center font-black text-xs text-blue-600">{{ user.username.charAt(0).toUpperCase() }}</div>
                  </div>
                  <div class="flex flex-col min-w-0">
                    <span class="text-sm font-bold text-[var(--text-color)] truncate group-hover:text-blue-600 transition-colors">{{ user.username }}</span>
                    <span class="text-[10px] font-medium text-[var(--text-muted)] truncate">{{ user.email }}</span>
                  </div>
                </div>
              </td>
              <td class="p-6">
                <span 
                    :class="[
                        'px-2.5 py-1 rounded-lg text-[9px] font-black uppercase tracking-widest border',
                        user.role === 'superadmin' ? 'border-purple-200 text-purple-600 bg-purple-50 dark:bg-purple-900/20 dark:border-purple-900/30' : 
                        user.role === 'admin' ? 'border-blue-200 text-blue-600 bg-blue-50 dark:bg-blue-900/20 dark:border-blue-900/30' : 
                        'border-gray-200 text-[var(--text-muted)] bg-gray-50 dark:bg-slate-700 dark:border-slate-600'
                    ]"
                >
                    {{ user.role }}
                </span>
              </td>
              <td class="p-6">
                <span class="text-[10px] font-bold text-[var(--text-color)] uppercase">{{ user.city || '?' }} / {{ user.state || '?' }}</span>
              </td>
              <td class="p-6">
                <span class="text-sm font-black text-blue-600 bg-blue-50 dark:bg-blue-900/20 px-2 py-0.5 rounded-lg">{{ user.api_key_count || 0 }}</span>
              </td>
              <td class="p-6">
                <span class="text-[10px] font-bold text-[var(--text-muted)] uppercase">{{ formatDate(user.last_login) }}</span>
              </td>
              <td class="p-6 text-right">
                <button class="p-2 text-[var(--text-muted)] hover:text-blue-600 transition-colors">
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"></path></svg>
                </button>
              </td>
            </tr>
            <tr v-if="users.length === 0 && !isLoading">
              <td colspan="6" class="p-24 text-center">
                <p class="text-sm font-bold text-[var(--text-muted)] uppercase tracking-widest italic">{{ t('admin.usersList.empty') }}</p>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <!-- Pagination Controls -->
    <div class="flex flex-col sm:flex-row items-center justify-between gap-6 pt-6 border-t border-[var(--border-color)]">
        <div class="flex flex-col sm:flex-row items-center gap-8">
            <div class="text-[10px] font-black uppercase tracking-widest text-[var(--text-muted)]">
                {{ t('admin.usersList.pageOf') }} <span class="text-[var(--text-color)] font-bold">{{ currentPage }}</span> {{ t('admin.usersList.of') }} <span class="text-[var(--text-color)] font-bold">{{ totalPages || 1 }}</span>
            </div>
            
            <div class="flex items-center gap-2">
                <span class="text-[10px] font-black uppercase tracking-widest text-[var(--text-muted)]">{{ t('admin.usersList.show') }}</span>
                <select v-model="itemsPerPage" class="bg-[var(--card-bg)] border border-[var(--border-color)] rounded-lg px-2 py-1 text-[10px] font-bold text-[var(--text-color)] outline-none focus:border-blue-500 cursor-pointer">
                    <option :value="10">10</option>
                    <option :value="30">30</option>
                    <option :value="60">60</option>
                    <option :value="100">100</option>
                </select>
            </div>
        </div>

        <div class="flex items-center gap-2">
            <BaseButton variant="outline" size="sm" :disabled="currentPage === 1 || isLoading" @click="currentPage--">
                {{ t('admin.usersList.previous') }}
            </BaseButton>
            
            <div v-if="totalPages > 0" class="hidden sm:flex items-center gap-1">
              <BaseButton 
                v-for="p in displayedPages" 
                :key="p" 
                @click="currentPage = p"
                size="square"
                normal-case
                :variant="currentPage === p ? 'primary' : 'ghost'"
                :class="{ 'shadow-md shadow-blue-200': currentPage === p }"
                :disabled="isLoading"
              >
                {{ p }}
              </BaseButton>
            </div>

            <BaseButton variant="outline" size="sm" :disabled="currentPage >= totalPages || isLoading" @click="currentPage++">
                {{ t('admin.usersList.next') }}
            </BaseButton>
        </div>
    </div>
  </div>
</template>

<style scoped>
@keyframes animate-in { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
.animate-in { animation: animate-in 0.4s ease-out forwards; }
</style>
