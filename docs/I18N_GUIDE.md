# Internationalization (i18n) Guide

Autum Stack Py supports **English (`en`)**, **Portuguese (`pt-BR`)**, and **Spanish (`es`)** out of the box.

## Backend i18n

- Translation files live in `backend/app/locales/{en,pt-BR,es}.json`.
- The HTTP middleware in `backend/app/main.py` resolves the locale from the `Accept-Language` header (with fallback to `en`) and sets `Content-Language` on the response.
- Use `t("key.path", **kwargs)` from `app.core.i18n` for error messages, emails, and system responses.
- Query `GET /locales` to inspect supported locales and the default locale.

## Frontend i18n

- Translation files live in `frontend/src/locales/{en,pt-BR,es}.json`.
- Use `const { t, locale, setLocale } = useI18n()` in Vue components.
- Users can persist their preferred language in `/profile`, which updates both the backend user record and the active frontend locale.
