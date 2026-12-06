import { resolve } from 'path'
import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import dts from 'vite-plugin-dts'

export default defineConfig({
  plugins: [
    vue(),
    dts({
      insertTypesEntry: true,
      tsconfigPath: './tsconfig.json',
      exclude: ['src/tests/**'],
    }),
  ],
  build: {
    lib: {
      entry: resolve(__dirname, 'src/index.ts'),
      name: 'AutumVue',
      fileName: 'autum-vue',
    },
    rollupOptions: {
      external: ['vue', 'pinia', 'vue-router', 'axios', 'vue-i18n'],
      output: {
        globals: {
          vue: 'Vue',
          pinia: 'Pinia',
          'vue-router': 'VueRouter',
          axios: 'axios',
        },
      },
    },
  },
  test: {
    environment: 'jsdom',
    globals: true,
  },
})
