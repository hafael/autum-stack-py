<script setup lang="ts">
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-color)] py-16 px-6">
    <div class="max-w-3xl mx-auto space-y-8">
      <h1 class="text-4xl font-extrabold text-[var(--text-color)] tracking-tight">Central de Ajuda</h1>
      <p class="text-base text-[var(--text-muted)] leading-relaxed">
        Precisa de suporte para configurar ou utilizar o {{ projectName }}? Confira os recursos disponíveis abaixo.
      </p>
      <div class="space-y-4">
        <div class="bg-[var(--card-bg)] p-6 rounded-2xl border border-[var(--border-color)]">
          <h3 class="font-bold text-[var(--text-color)] mb-1">Autenticação e Perfil</h3>
          <p class="text-sm text-[var(--text-muted)]">Gerencie seus dados, foto de perfil, senha e chaves de API diretamente na aba Perfil.</p>
        </div>
        <div class="bg-[var(--card-bg)] p-6 rounded-2xl border border-[var(--border-color)]">
          <h3 class="font-bold text-[var(--text-color)] mb-1">Documentação da API</h3>
          <p class="text-sm text-[var(--text-muted)]">Acesse <code>/docs</code> no servidor da API para visualizar o Swagger interativo gerado pelo FastAPI.</p>
        </div>
      </div>
    </div>
  </div>
</template>
