<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import axios from 'axios'
import BaseInput from '../ui/BaseInput.vue'
import BaseSelect from '../ui/BaseSelect.vue'
import BaseButton from '../ui/BaseButton.vue'

const profile = defineModel<any>('profile', { required: true })
const passwordForm = defineModel<any>('passwordForm', { required: true })

defineProps<{
  isSaving: boolean;
}>()

defineEmits(['submit'])

const states = ref<any[]>([])
const cities = ref<any[]>([])
const isLoadingCities = ref(false)

const fetchStates = async () => {
  try {
    const response = await axios.get('https://servicodados.ibge.gov.br/api/v1/localidades/estados?orderBy=nome')
    states.value = response.data.map((s: any) => ({ label: `${s.nome} (${s.sigla})`, value: s.sigla }))
  } catch (error) {
    console.error('Erro ao carregar estados:', error)
  }
}

const fetchCities = async (uf: string) => {
  if (!uf) {
    cities.value = []
    return
  }
  isLoadingCities.value = true
  try {
    const response = await axios.get(`https://servicodados.ibge.gov.br/api/v1/localidades/estados/${uf}/municipios?orderBy=nome`)
    cities.value = response.data.map((c: any) => ({ label: c.nome, value: c.nome }))
  } catch (error) {
    console.error('Erro ao carregar cidades:', error)
  } finally {
    isLoadingCities.value = false
  }
}

watch(() => profile.value.state, (newUF) => {
  fetchCities(newUF)
})

onMounted(() => {
  fetchStates()
  if (profile.value.state) {
    fetchCities(profile.value.state)
  }
})
</script>

<template>
  <div class="w-full">
     <form @submit.prevent="$emit('submit')" class="space-y-8">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
           <div class="md:col-span-2">
              <BaseInput label="Nome Completo" v-model="profile.full_name" placeholder="Seu nome real" />
           </div>
           
           <BaseInput label="Nickname" v-model="profile.username" />
           
           <BaseInput label="E-mail" v-model="profile.email" type="email" disabled />

           <BaseSelect 
             label="Estado (UF)" 
             v-model="profile.state" 
             :options="states" 
             placeholder="Selecione o Estado" 
           />
           
           <BaseSelect 
             label="Cidade" 
             v-model="profile.city" 
             :options="cities" 
             :disabled="!profile.state || isLoadingCities"
             :placeholder="isLoadingCities ? 'Carregando...' : 'Selecione a Cidade'" 
           />
        </div>
        
        <div class="pt-8 border-t border-[var(--border-color)]">
          <h4 class="text-xs font-bold text-[var(--text-color)] uppercase tracking-widest mb-6 px-1 opacity-80">Segurança</h4>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
             <BaseInput label="Nova Senha" v-model="passwordForm.password" type="password" placeholder="••••••••" />
             <BaseInput label="Confirmar Senha" v-model="passwordForm.confirmPassword" type="password" placeholder="••••••••" />
          </div>
        </div>

        <div class="flex justify-end pt-4">
           <BaseButton type="submit" size="lg" :loading="isSaving">
              Salvar Alterações
           </BaseButton>
        </div>
     </form>
  </div>
</template>
