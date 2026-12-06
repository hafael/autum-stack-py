export type LogLevel = 'DEBUG' | 'INFO' | 'WARNING' | 'ERROR' | 'CRITICAL'

export interface LogPayload {
  level: LogLevel
  message: string
  context?: Record<string, unknown>
  url?: string
  client_timestamp: string
}

export interface CreateLoggerOptions {
  baseURL?: string
  level?: LogLevel
  endpoint?: string
}

const LEVEL_PRIORITY: Record<LogLevel, number> = {
  DEBUG: 10,
  INFO: 20,
  WARNING: 30,
  ERROR: 40,
  CRITICAL: 50,
}

function writeToConsole(
  level: LogLevel,
  message: string,
  context?: Record<string, unknown>
): void {
  const prefix = `[${level}]`
  if (level === 'DEBUG') {
    console.debug(prefix, message, context ?? '')
  } else if (level === 'INFO') {
    console.info(prefix, message, context ?? '')
  } else if (level === 'WARNING') {
    console.warn(prefix, message, context ?? '')
  } else {
    console.error(prefix, message, context ?? '')
  }
}

export function createLogger(options: CreateLoggerOptions = {}) {
  const baseURL = (options.baseURL ?? 'http://localhost:8000').replace(/\/$/, '')
  const configuredLevel = (options.level ?? 'INFO').toUpperCase() as LogLevel
  const minLevelPriority = LEVEL_PRIORITY[configuredLevel] ?? LEVEL_PRIORITY.INFO
  const endpoint = options.endpoint ?? '/logs/frontend'

  async function sendToBackend(payload: LogPayload): Promise<void> {
    if (typeof fetch !== 'function') return
    try {
      await fetch(`${baseURL}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
        keepalive: true,
      })
    } catch {
      // Never throw or recurse if logging transport fails
    }
  }

  function log(level: LogLevel, message: string, context?: Record<string, unknown>): void {
    if ((LEVEL_PRIORITY[level] ?? 0) < minLevelPriority) return

    writeToConsole(level, message, context)

    const payload: LogPayload = {
      level,
      message: String(message).slice(0, 4000),
      context,
      url: typeof window !== 'undefined' ? window.location.href : undefined,
      client_timestamp: new Date().toISOString(),
    }

    void sendToBackend(payload)
  }

  return {
    log,
    debug: (message: string, context?: Record<string, unknown>) => log('DEBUG', message, context),
    info: (message: string, context?: Record<string, unknown>) => log('INFO', message, context),
    warning: (message: string, context?: Record<string, unknown>) => log('WARNING', message, context),
    error: (message: string, context?: Record<string, unknown>) => log('ERROR', message, context),
    critical: (message: string, context?: Record<string, unknown>) => log('CRITICAL', message, context),
  }
}
