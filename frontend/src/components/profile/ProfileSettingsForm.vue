<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import axios from 'axios'
import { useI18n } from '../../i18n'
import BaseInput from '../ui/BaseInput.vue'
import BaseSelect from '../ui/BaseSelect.vue'
import BaseButton from '../ui/BaseButton.vue'

const { t, availableLocales } = useI18n()
const enableBrIbge = import.meta.env.VITE_ENABLE_BR_IBGE === 'true'

const languageOptions = computed(() =>
  availableLocales.map((loc) => ({ label: loc.name, value: loc.code }))
)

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
  if (enableBrIbge) {
    fetchCities(newUF)
  }
})

onMounted(() => {
  if (enableBrIbge) {
    fetchStates()
    if (profile.value.state) {
      fetchCities(profile.value.state)
    }
  }
})
</script>

<template>
  <div class="w-full">
     <form @submit.prevent="$emit('submit')" class="space-y-8">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
           <div class="md:col-span-2">
              <BaseInput :label="t('profile.form.fullName')" v-model="profile.full_name" :placeholder="t('profile.form.fullNamePlaceholder')" />
           </div>
           
           <BaseInput :label="t('profile.form.username')" v-model="profile.username" />
           
           <BaseInput :label="t('profile.form.email')" v-model="profile.email" type="email" disabled />

           <div class="md:col-span-2">
              <BaseSelect
                :label="t('profile.form.language')"
                v-model="profile.language"
                :options="languageOptions"
                :placeholder="t('profile.form.languagePlaceholder')"
              />
           </div>

           <template v-if="enableBrIbge">
             <BaseSelect 
               :label="t('profile.form.state')" 
               v-model="profile.state" 
               :options="states" 
               :placeholder="t('profile.form.stateSelectPlaceholder')" 
             />
             
             <BaseSelect 
               :label="t('profile.form.city')" 
               v-model="profile.city" 
               :options="cities" 
               :disabled="!profile.state || isLoadingCities"
               :placeholder="isLoadingCities ? t('common.loading') : t('profile.form.citySelectPlaceholder')" 
             />
           </template>

           <template v-else>
             <BaseInput
               :label="t('profile.form.state')"
               v-model="profile.state"
               :placeholder="t('profile.form.statePlaceholder')"
             />

             <BaseInput
               :label="t('profile.form.city')"
               v-model="profile.city"
               :placeholder="t('profile.form.cityPlaceholder')"
             />
           </template>
        </div>
        
        <div class="pt-8 border-t border-[var(--border-color)]">
          <h4 class="text-xs font-bold text-[var(--text-color)] uppercase tracking-widest mb-6 px-1 opacity-80">{{ t('profile.form.securitySection') }}</h4>
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
             <BaseInput :label="t('profile.form.newPassword')" v-model="passwordForm.password" type="password" placeholder="••••••••" />
             <BaseInput :label="t('profile.form.confirmPassword')" v-model="passwordForm.confirmPassword" type="password" placeholder="••••••••" />
          </div>
        </div>

        <div class="flex justify-end pt-4">
           <BaseButton type="submit" size="lg" :loading="isSaving">
              {{ t('profile.form.saveChanges') }}
           </BaseButton>
        </div>
     </form>
  </div>
</template>
