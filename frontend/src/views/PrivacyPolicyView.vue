<script setup lang="ts">
const projectName = import.meta.env.VITE_PROJECT_NAME || 'App Boilerplate'
</script>

<template>
  <div class="min-h-screen bg-[var(--bg-color)] py-16 px-6">
    <div class="max-w-3xl mx-auto space-y-6">
      <h1 class="text-4xl font-extrabold text-[var(--text-color)] tracking-tight">Política de Privacidade</h1>
      <p class="text-sm text-[var(--text-muted)] leading-relaxed">
        Esta Política de Privacidade descreve como o <strong>{{ projectName }}</strong> coleta, utiliza e protege os dados pessoais fornecidos pelos usuários em conformidade com a legislação aplicável (incluindo a LGPD - Lei nº 13.709/2018).
      </p>
      <div class="bg-[var(--card-bg)] p-6 rounded-2xl border border-[var(--border-color)] space-y-4 text-sm text-[var(--text-muted)] leading-relaxed">
        <p><strong>1. Dados Coletados:</strong> Nome de usuário, e-mail, senha criptografada e informações opcionais de perfil.</p>
        <p><strong>2. Finalidade:</strong> Autenticação, segurança da conta, recuperação de acesso e comunicação essencial do sistema.</p>
        <p><strong>3. Segurança:</strong> Senhas são armazenadas com hash seguro (bcrypt) e comunicações são protegidas via HTTPS/TLS.</p>
      </div>
    </div>
  </div>
</template>
