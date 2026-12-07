# @autum/stack-py-vue

> [Documentation (GitHub Pages)](https://hafael.github.io/autum-stack-py/) · [GitHub Repository](https://github.com/hafael/autum-stack-py) · [npm](https://www.npmjs.com/package/@autum/stack-py-vue)

Reusable Vue 3 UI components, parameterized Axios API client, Pinia stores (`auth` and `theme`), i18n helpers, and logging/toast services for **Autum Stack Py** applications.

---

## Installation

```bash
npm install @autum/stack-py-vue
```

### Peer Dependencies

Make sure the following peer dependencies are installed in your Vue 3 project:

- `vue` (`^3.4.0`)
- `pinia` (`^2.1.0`)
- `vue-router` (`^4.3.0`)
- `vue-i18n` (`^9.0.0 || ^10.0.0 || ^11.0.0`)
- `axios` (`^1.7.0`)

---

## Usage

### 1. API Client (`createApiClient`)

Creates an Axios instance configured with locale headers, CSRF token handling, and session-expiration / error callbacks:

```ts
import { createApiClient } from '@autum/stack-py-vue'
import { getLocale } from './i18n'

const client = createApiClient({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  getLocale,
  onSessionExpired: () => {
    window.location.href = '/login?expired=true'
  },
})

export const getCsrfToken = client.getCsrfToken
export const authApi = client.authApi
export default client.api
```

### 2. Auth & Theme Stores (`createAuthStore`, `useThemeStore`)

```ts
import { createAuthStore, useThemeStore } from '@autum/stack-py-vue'
import api, { getCsrfToken } from '../services/api'
import { getLocale, isSupportedLocale, setLocale } from '../i18n'

export const useAuthStore = createAuthStore({
  api,
  getCsrfToken,
  getLocale,
  isSupportedLocale,
  setLocale,
})
```

### 3. i18n (`createAutumI18n`)

Merges your application's locale dictionaries on top of the built-in framework translations:

```ts
import { createAutumI18n, type LocaleDictionary } from '@autum/stack-py-vue'

const i18n = createAutumI18n({
  defaultLocale: 'en',
  messages: appMessages as Record<string, LocaleDictionary>,
})

export const { availableLocales, getLocale, setLocale, isSupportedLocale, t, useI18n } = i18n
```

### 4. Logger & Toast Services (`createLogger`, `toastService`)

```ts
import { createLogger, toastService } from '@autum/stack-py-vue'

export const logger = createLogger({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  level: 'INFO',
})

toastService.success('Saved successfully!')
```

### 5. UI Components

Exported components:

- `BaseButton`
- `BaseDropdown`
- `BaseInput`
- `BaseSelect`
- `DeleteConfirmModal`
- `ToastContainer`

```vue
<script setup lang="ts">
import { BaseButton, BaseInput, ToastContainer } from '@autum/stack-py-vue'
</script>
```

---

## Documentation & License

- **Documentation:** [https://hafael.github.io/autum-stack-py/](https://hafael.github.io/autum-stack-py/)
- **Source & Issues:** [https://github.com/hafael/autum-stack-py](https://github.com/hafael/autum-stack-py)
- **License:** MIT
