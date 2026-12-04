<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../../services/api'
import toastService from '../../services/toastService'
import BaseButton from '../ui/BaseButton.vue'
import BaseInput from '../ui/BaseInput.vue'
import DeleteConfirmModal from '../ui/DeleteConfirmModal.vue'

const keys = ref<any[]>([])
const isLoading = ref(true)
const isCreating = ref(false)
const newKeyName = ref('')
const generatedKey = ref<string | null>(null)
const showCreatedModal = ref(false)

// Delete State
const showDeleteModal = ref(false)
const keyToDelete = ref<any>(null)
const isDeleting = ref(false)

const fetchKeys = async () => {
    isLoading.value = true
    try {
        const response = await api.get('/auth/api-keys')
        keys.value = response.data
    } catch (error) {
        toastService.error('Erro ao carregar chaves de API')
    } finally {
        isLoading.value = false
    }
}

const handleCreateKey = async () => {
    if (!newKeyName.value) return
    isCreating.value = true
    try {
        const response = await api.post('/auth/api-keys', { name: newKeyName.value })
        generatedKey.value = response.data.raw_key
        showCreatedModal.value = true
        newKeyName.value = ''
        await fetchKeys()
    } catch (error) {
        toastService.error('Erro ao gerar chave de API')
    } finally {
        isCreating.value = false
    }
}

const openDeleteModal = (key: any) => {
    keyToDelete.value = key
    showDeleteModal.value = true
}

const confirmDelete = async () => {
    if (!keyToDelete.value) return
    isDeleting.value = true
    try {
        await api.delete(`/auth/api-keys/${keyToDelete.value.id}`)
        toastService.success('Chave revogada com sucesso')
        await fetchKeys()
    } catch (error) {
        toastService.error('Erro ao revogar chave')
    } finally {
        isDeleting.value = false
        showDeleteModal.value = false
        keyToDelete.value = null
    }
}

const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text)
    toastService.success('Chave copiada para a área de transferência!')
}

const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleDateString('pt-BR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric'
    })
}

onMounted(fetchKeys)
</script>

<template>
  <div class="space-y-8">
    <!-- Creation Form -->
    <div class="bg-blue-50/30 dark:bg-blue-900/5 p-6 rounded-3xl border border-blue-100/50 dark:border-blue-900/20">
        <h4 class="text-xs font-bold text-[var(--text-color)] uppercase tracking-widest mb-4 opacity-80">Gerar Nova Chave</h4>
        <div class="flex flex-col sm:flex-row gap-4">
            <div class="flex-1">
                <BaseInput 
                    v-model="newKeyName" 
                    placeholder="Ex: Integração Zapier, Script Python..." 
                    @keyup.enter="handleCreateKey"
                />
            </div>
            <BaseButton :loading="isCreating" :disabled="!newKeyName" @click="handleCreateKey" class="shrink-0">
                Gerar Chave
            </BaseButton>
        </div>
        <p class="text-[10px] text-[var(--text-muted)] mt-4 font-medium italic">
            * Use nomes descritivos para identificar onde cada chave está sendo utilizada.
        </p>
    </div>

    <!-- Keys List -->
    <div class="space-y-4">
        <div v-if="isLoading" class="flex justify-center py-10">
            <div class="animate-spin rounded-full h-8 w-8 border-t-2 border-b-2 border-blue-600"></div>
        </div>
        
        <div v-else-if="keys.length === 0" class="text-center py-10 bg-[var(--bg-color)] rounded-2xl border border-dashed border-[var(--border-color)]">
            <p class="text-sm text-[var(--text-muted)] font-medium">Você ainda não possui chaves de API ativas.</p>
        </div>

        <div v-else class="grid grid-cols-1 gap-4">
            <div v-for="key in keys" :key="key.id" class="flex items-center justify-between p-5 bg-[var(--card-bg)] rounded-2xl border border-[var(--border-color)] shadow-sm group hover:border-blue-300 transition-all">
                <div class="flex items-center gap-4 min-w-0">
                    <div class="w-10 h-10 bg-blue-500/10 text-blue-600 rounded-xl flex items-center justify-center shrink-0">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z"></path></svg>
                    </div>
                    <div class="min-w-0">
                        <h5 class="font-bold text-[var(--text-color)] text-sm truncate">{{ key.name }}</h5>
                        <div class="flex items-center gap-2 mt-0.5">
                            <code class="text-[10px] bg-gray-100 dark:bg-slate-800 px-1.5 py-0.5 rounded text-[var(--text-muted)] font-mono">{{ key.prefix }}</code>
                            <span class="text-[10px] text-gray-300 dark:text-slate-700">•</span>
                            <span class="text-[10px] text-[var(--text-muted)] font-bold uppercase tracking-tighter">Criada em {{ formatDate(key.created_at) }}</span>
                        </div>
                    </div>
                </div>
                <div class="flex items-center gap-2 ml-4">
                    <div class="text-right hidden sm:block mr-4">
                        <p class="text-[9px] font-black uppercase text-[var(--text-muted)] tracking-widest leading-none">Último Uso</p>
                        <p class="text-[10px] font-bold text-[var(--text-color)] mt-1 uppercase">{{ key.last_used_at ? formatDate(key.last_used_at) : 'Nunca usada' }}</p>
                    </div>
                    <BaseButton variant="ghost" size="square" class="!text-red-600 hover:!bg-red-50 dark:hover:!bg-red-900/10" @click="openDeleteModal(key)" title="Revogar Chave">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>
                    </BaseButton>
                </div>
            </div>
        </div>
    </div>

    <!-- Success Modal (One-time Key Display) -->
    <Teleport to="body">
        <div v-if="showCreatedModal" class="fixed inset-0 z-[600] flex items-center justify-center p-4">
            <div class="absolute inset-0 bg-black/60 backdrop-blur-sm" @click="showCreatedModal = false"></div>
            <div class="bg-[var(--card-bg)] w-full max-w-lg rounded-3xl p-8 border border-[var(--border-color)] shadow-2xl relative animate-in slide-in-from-bottom-4 duration-300">
                <div class="flex flex-col items-center text-center mb-8">
                    <div class="w-16 h-16 bg-green-500/20 text-green-600 rounded-2xl flex items-center justify-center mb-4">
                        <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"></path></svg>
                    </div>
                    <h3 class="text-2xl font-black text-[var(--text-color)] tracking-tight">Chave Gerada com Sucesso!</h3>
                    <p class="text-sm text-[var(--text-muted)] mt-2">Copie sua chave agora. Por segurança, ela não será exibida novamente.</p>
                </div>

                <div class="bg-[var(--bg-color)] p-5 rounded-2xl border-2 border-blue-500/30 mb-8 flex items-center justify-between gap-4 group">
                    <code class="text-sm font-black font-mono text-blue-600 break-all select-all">{{ generatedKey }}</code>
                    <button @click="copyToClipboard(generatedKey!)" class="p-2 hover:bg-blue-100 dark:hover:bg-blue-900/20 rounded-lg transition-colors text-blue-600" title="Copiar Chave">
                        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 5H6a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2v-1M8 5a2 2 0 002 2h2a2 2 0 002-2M8 5a2 2 0 012-2h2a2 2 0 012 2m0 0h2a2 2 0 012 2v3m2 4H10m0 0l3-3m-3 3l3 3"></path></svg>
                    </button>
                </div>

                <BaseButton block size="lg" @click="showCreatedModal = false">
                    Entendido, já salvei!
                </BaseButton>
            </div>
        </div>
    </Teleport>

    <!-- Delete Modal -->
    <DeleteConfirmModal 
        :show="showDeleteModal"
        title="Revogar Chave de API"
        message="Tem certeza que deseja revogar esta chave? Qualquer integração utilizando-a parará de funcionar imediatamente."
        :loading="isDeleting"
        @confirm="confirmDelete"
        @cancel="showDeleteModal = false"
    />

    <!-- Documentation Section -->
    <div class="pt-10 border-t border-[var(--border-color)]">
        <h4 class="text-xs font-bold text-[var(--text-color)] uppercase tracking-widest mb-6 opacity-80">Guia de Integração Rápida</h4>
        <div class="space-y-6">
            <!-- Step 1 -->
            <div class="bg-[var(--bg-color)] p-6 rounded-2xl border border-[var(--border-color)] shadow-sm">
                <p class="text-xs font-bold text-[var(--text-color)] mb-4 flex items-center gap-2">
                    <span class="w-5 h-5 bg-blue-600 text-white rounded-full flex items-center justify-center text-[10px]">1</span>
                    Testar Autenticação (Ping)
                </p>
                <p class="text-xs text-[var(--text-muted)] mb-4">Envie sua chave no cabeçalho <code>X-API-Key</code> para autenticar requisições externas.</p>
                <div class="bg-black rounded-xl p-4 overflow-x-auto border border-white/5">
                    <pre class="text-[10px] text-lime-400 font-mono leading-relaxed">curl -X GET "https://seu-dominio.com/api/v1/ping" \
     -H "X-API-Key: ak_live_sua_chave"</pre>
                </div>
            </div>

            <!-- Step 2 -->
            <div class="bg-[var(--bg-color)] p-6 rounded-2xl border border-[var(--border-color)] shadow-sm">
                <p class="text-xs font-bold text-[var(--text-color)] mb-4 flex items-center gap-2">
                    <span class="w-5 h-5 bg-blue-600 text-white rounded-full flex items-center justify-center text-[10px]">2</span>
                    Consultar Dados do Usuário
                </p>
                <p class="text-xs text-[var(--text-muted)] mb-4">Recupere o perfil associado à chave de API.</p>
                <div class="bg-black rounded-xl p-4 overflow-x-auto border border-white/5">
                    <pre class="text-[10px] text-lime-400 font-mono leading-relaxed">curl -X GET "https://seu-dominio.com/api/v1/me" \
     -H "X-API-Key: ak_live_sua_chave"</pre>
                </div>
            </div>
        </div>
    </div>
  </div>
</template>
