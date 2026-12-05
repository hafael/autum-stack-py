<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../../services/api'
import toastService from '../../services/toastService'
import { useAuthStore } from '../../stores/auth'
import { useI18n } from '../../i18n'
import DeleteConfirmModal from '../../components/ui/DeleteConfirmModal.vue'
import BaseButton from '../../components/ui/BaseButton.vue'

const route = useRoute()
const router = useRouter()
const auth = useAuthStore()
const { t, locale } = useI18n()
const user = ref<any>(null)
const isLoading = ref(true)
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

// Modal State
const showConfirmModal = ref(false)
const modalTitle = ref('')
const modalMessage = ref('')
const modalVariant = ref<'primary' | 'danger'>('primary')

const fetchUser = async () => {
    isLoading.value = true
    try {
        const res = await api.get(`/admin/users/${route.params.id}`)
        user.value = res.data
    } catch (e) {
        toastService.error(t('admin.userDetail.loadError'))
        router.push('/admin/users')
    } finally {
        isLoading.value = false
    }
}

const confirmToggleRole = () => {
    if (!user.value) return
    const isRevoking = user.value.role === 'admin'
    modalTitle.value = isRevoking ? t('admin.userDetail.revokeAccessTitle') : t('admin.userDetail.grantAccessTitle')
    modalMessage.value = isRevoking 
        ? t('admin.userDetail.revokeAccessMsg', { username: user.value.username }) 
        : t('admin.userDetail.grantAccessMsg', { username: user.value.username })
    modalVariant.value = isRevoking ? 'danger' : 'primary'
    showConfirmModal.value = true
}

const handleToggleRole = async () => {
    showConfirmModal.value = false
    if (!user.value) return
    
    const newRole = user.value.role === 'admin' ? 'user' : 'admin'
    
    try {
        await api.post(`/admin/users/${user.value.id}/role`, { role: newRole })
        toastService.success(t('admin.userDetail.roleUpdated'))
        await fetchUser()
    } catch (e) {
        toastService.error(t('admin.userDetail.roleUpdateError'))
    }
}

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

onMounted(fetchUser)
</script>

<template>
  <div class="max-w-5xl mx-auto pb-20 animate-in">
    <!-- Header -->
    <header class="flex items-center gap-4 mb-10">
      <BaseButton variant="ghost" size="square" @click="router.push('/admin/users')">
        <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"></path></svg>
      </BaseButton>
      <div>
        <h1 class="text-3xl font-extrabold text-[var(--text-color)] tracking-tight">{{ t('admin.userDetail.title') }}</h1>
        <p class="text-[var(--text-muted)] font-medium text-sm">{{ t('admin.userDetail.subtitle') }}</p>
      </div>
    </header>

    <div v-if="isLoading" class="p-20 text-center">
        <div class="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-600 mx-auto"></div>
    </div>

    <div v-else-if="user" class="space-y-8">
      <!-- Top Card: Profile Info -->
      <div class="bg-[var(--card-bg)] rounded-3xl border border-[var(--border-color)] shadow-sm overflow-hidden transition-colors duration-200">
        <div class="h-32 bg-blue-600/5 relative border-b border-[var(--border-color)]">
            <div class="absolute -bottom-12 left-8 flex items-end gap-6">
                <div class="w-32 h-32 rounded-3xl bg-[var(--surface-color)] border-4 border-[var(--card-bg)] shadow-xl overflow-hidden">
                    <img v-if="user.avatar_url" :src="user.avatar_url.startsWith('http') ? user.avatar_url : `${API_URL}${user.avatar_url}`" class="w-full h-full object-cover" />
                    <div v-else class="w-full h-full flex items-center justify-center font-black text-4xl text-blue-600 bg-blue-500/10">{{ user.username.charAt(0).toUpperCase() }}</div>
                </div>
                <div class="mb-4">
                    <div class="flex items-center gap-3">
                        <h3 class="text-4xl font-black uppercase italic tracking-tighter text-[var(--text-color)]">{{ user.username }}</h3>
                        <span 
                            :class="[
                                'px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-widest border',
                                user.role === 'superadmin' ? 'border-purple-200 text-purple-600 bg-purple-50 dark:bg-purple-900/20 dark:border-purple-900/30' : 
                                user.role === 'admin' ? 'border-blue-200 text-blue-600 bg-blue-50 dark:bg-blue-900/20 dark:border-blue-900/30' : 
                                'border-gray-200 text-gray-500 bg-gray-50 dark:bg-slate-700'
                            ]"
                        >
                            {{ user.role }}
                        </span>
                    </div>
                    <p class="text-[var(--text-muted)] font-bold uppercase text-xs tracking-widest">{{ user.email }}</p>
                </div>
            </div>
            
            <div v-if="auth.isSuperAdmin && user.role !== 'superadmin'" class="absolute bottom-4 right-8">
                <BaseButton 
                    @click="confirmToggleRole"
                    :variant="user.role === 'admin' ? 'danger' : 'primary'"
                    size="sm"
                >
                    {{ user.role === 'admin' ? t('admin.userDetail.revokeAdmin') : t('admin.userDetail.makeAdmin') }}
                </BaseButton>
            </div>
        </div>
        
        <div class="pt-16 pb-8 px-8 grid grid-cols-1 md:grid-cols-3 gap-8">
            <div class="space-y-1">
                <p class="text-[10px] font-black text-[var(--text-muted)] uppercase tracking-widest">{{ t('admin.userDetail.fullName') }}</p>
                <p class="font-bold text-[var(--text-color)] uppercase">{{ user.full_name || t('common.notProvided') }}</p>
            </div>
            <div class="space-y-1">
                <p class="text-[10px] font-black text-[var(--text-muted)] uppercase tracking-widest">{{ t('admin.userDetail.location') }}</p>
                <p class="font-bold text-[var(--text-color)] uppercase">{{ user.city || '?' }} / {{ user.state || '?' }}</p>
            </div>
            <div class="space-y-1">
                <p class="text-[10px] font-black text-[var(--text-muted)] uppercase tracking-widest">{{ t('admin.userDetail.memberSince') }}</p>
                <p class="font-bold text-[var(--text-color)] uppercase">{{ formatDate(user.created_at) }}</p>
            </div>
        </div>
      </div>

      <!-- Stats Grid -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-6">
        <div class="bg-[var(--card-bg)] p-8 rounded-3xl border border-[var(--border-color)] shadow-sm relative overflow-hidden group">
            <p class="text-[10px] font-black uppercase text-[var(--text-muted)] tracking-widest mb-4">{{ t('admin.userDetail.apiKeys') }}</p>
            <h4 class="text-4xl font-black text-[var(--text-color)] tracking-tighter">{{ user.api_key_count || 0 }}</h4>
            <p class="text-[10px] font-bold text-blue-600 uppercase mt-2">{{ t('admin.userDetail.registeredKeys') }}</p>
        </div>

        <div class="bg-[var(--card-bg)] p-8 rounded-3xl border border-[var(--border-color)] shadow-sm relative overflow-hidden group">
            <p class="text-[10px] font-black uppercase text-[var(--text-muted)] tracking-widest mb-4">{{ t('admin.userDetail.status') }}</p>
            <h4 class="text-3xl font-black text-blue-600 uppercase italic">{{ t('admin.userDetail.active') }}</h4>
            <p class="text-[10px] font-bold text-[var(--text-muted)] uppercase mt-2">{{ t('admin.userDetail.verifiedAccount') }}</p>
        </div>
      </div>

      <div class="grid grid-cols-1 gap-8">
          <!-- Recent Activity -->
          <div class="bg-[var(--card-bg)] rounded-3xl border border-[var(--border-color)] p-8 shadow-sm">
              <h4 class="text-xs font-black uppercase tracking-widest text-[var(--text-muted)] mb-8 flex items-center gap-2">
                <svg class="w-5 h-5 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z"></path></svg>
                {{ t('admin.userDetail.systemActivity') }}
              </h4>
              <div class="space-y-4">
                  <div class="flex justify-between items-center p-5 bg-[var(--bg-color)] rounded-2xl border border-[var(--border-color)]">
                      <div class="flex flex-col">
                          <span class="text-[10px] font-black uppercase text-[var(--text-muted)] tracking-widest">{{ t('admin.userDetail.lastLogin') }}</span>
                          <span class="font-bold text-[var(--text-color)] text-sm uppercase">{{ formatDate(user.last_login) }}</span>
                      </div>
                      <span class="px-2.5 py-1 bg-green-500/10 text-green-600 text-[10px] font-black rounded-lg uppercase">{{ t('admin.userDetail.active') }}</span>
                  </div>
                  <div class="flex justify-between items-center p-5 bg-[var(--bg-color)] rounded-2xl border border-[var(--border-color)]">
                      <div class="flex flex-col">
                          <span class="text-[10px] font-black uppercase text-[var(--text-muted)] tracking-widest">{{ t('admin.userDetail.systemRole') }}</span>
                          <span class="font-bold text-[var(--text-color)] text-sm uppercase">{{ user.role }}</span>
                      </div>
                      <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z"></path></svg>
                  </div>
              </div>
          </div>
      </div>
    </div>

    <!-- Admin Confirmation Modal -->
    <DeleteConfirmModal
      :show="showConfirmModal"
      :title="modalTitle"
      :message="modalMessage"
      :confirmText="t('admin.userDetail.confirmChange')"
      @confirm="handleToggleRole"
      @cancel="showConfirmModal = false"
    />
  </div>
</template>

<style scoped>
@keyframes animate-in { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: translateY(0); } }
.animate-in { animation: animate-in 0.4s ease-out forwards; }
</style>
