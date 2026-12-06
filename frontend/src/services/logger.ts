import { createLogger, type LogLevel } from '@autum/stack-py-vue'

export type { LogLevel, LogPayload } from '@autum/stack-py-vue'

export const logger = createLogger({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  level: (import.meta.env.VITE_LOG_LEVEL || 'INFO').toUpperCase() as LogLevel,
})
