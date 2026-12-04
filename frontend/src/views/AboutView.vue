<script setup lang="ts">
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-color)] py-16 px-6">
    <div class="max-w-3xl mx-auto space-y-8">
      <h1 class="text-4xl font-extrabold text-[var(--text-color)] tracking-tight">Sobre o {{ projectName }}</h1>
      <p class="text-base text-[var(--text-muted)] leading-relaxed">
        O {{ projectName }} foi construído sobre uma arquitetura full-stack moderna e desacoplada, projetada para acelerar o desenvolvimento de aplicações web escaláveis e seguras.
      </p>
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-6">
        <div class="bg-[var(--card-bg)] p-6 rounded-2xl border border-[var(--border-color)]">
          <h3 class="font-bold text-[var(--text-color)] mb-2">Backend</h3>
          <p class="text-sm text-[var(--text-muted)]">Python, FastAPI, SQLAlchemy, Alembic e PostgreSQL com autenticação JWT e API Keys.</p>
        </div>
        <div class="bg-[var(--card-bg)] p-6 rounded-2xl border border-[var(--border-color)]">
          <h3 class="font-bold text-[var(--text-color)] mb-2">Frontend</h3>
          <p class="text-sm text-[var(--text-muted)]">Vue.js 3, TypeScript, Pinia, Vue Router e Tailwind CSS com suporte a tema claro/escuro.</p>
        </div>
      </div>
    </div>
  </div>
</template>
