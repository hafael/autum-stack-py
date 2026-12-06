import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import { logger } from './services/logger'

import './assets/main.css'

const app = createApp(App)

app.config.errorHandler = (err, _instance, info) => {
    const message = err instanceof Error ? err.message : String(err)
    logger.error(`Vue unhandled error: ${message}`, {
        info,
        stack: err instanceof Error ? err.stack : undefined,
    })
}

window.addEventListener('error', (event) => {
    logger.error(`Uncaught window error: ${event.message}`, {
        filename: event.filename,
        lineno: event.lineno,
        colno: event.colno,
    })
})

window.addEventListener('unhandledrejection', (event) => {
    const reason = event.reason instanceof Error ? event.reason.message : String(event.reason)
    logger.error(`Unhandled promise rejection: ${reason}`, {
        stack: event.reason instanceof Error ? event.reason.stack : undefined,
    })
})

app.use(createPinia())
app.use(router)

app.mount('#app')

// Register Service Worker for PWA
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js').then(registration => {
            logger.debug('SW registered', { scope: registration.scope });
        }).catch(registrationError => {
            logger.warning('SW registration failed', { error: String(registrationError) });
        });
    });
}
