# Autum Stack Py — Upgrade Guide & SemVer Policy

> This guide explains how applications built on **Autum Stack Py** (`autum-framework` + `@autum/stack-py-vue`) upgrade safely across versions without merge conflicts in domain code.

---

## 1. Semantic Versioning (SemVer) Policy

Both **`autum-framework`** (PyPI) and **`@autum/stack-py-vue`** (npm) follow [Semantic Versioning 2.0.0](https://semver.org/):

- **PATCH (`1.0.x`)**: Security fixes, bug fixes, and internal optimizations. 100% backwards-compatible; no breaking changes or required migrations.
- **MINOR (`1.x.0`)**: New backwards-compatible features (e.g., new storage drivers, CLI flags, UI props, optional settings, additive framework migrations). Any API scheduled for removal in the next major release is **deprecated** here first.
- **MAJOR (`x.0.0`)**: Breaking changes to the Public API Contract or removal of previously deprecated APIs. Always accompanied by a dedicated migration section in this document and `CHANGELOG.md`.

### Deprecation Policy

1. **No surprise removals**: Public symbols, settings, router factories, and Vue exports are **never** removed in a `MINOR` or `PATCH` release.
2. **Minimum one-minor deprecation window**: Before removing or renaming a public API in `2.0.0`, it is marked deprecated in a `1.x.0` release:
   - **Backend (`autum-framework`)**: Emits `warnings.warn("...", DeprecationWarning, stacklevel=2)` with the replacement symbol and target removal version.
   - **Frontend (`@autum/stack-py-vue`)**: Emits a `console.warn("[autum-vue] Deprecated: ...")` in development mode (`import.meta.env.DEV`) and marks the TypeScript symbol with `@deprecated` JSDoc.
3. **Configuration compatibility**: Deprecated `AutumSettings` environment variables continue to be read with a startup warning until the next major release.

---

## 2. Public API Contract (Stable vs. Internal)

Only symbols listed as **Public API** are covered by SemVer stability guarantees. Importing from private/internal modules is unsupported and may change in any `MINOR` or `PATCH` release.

### `autum-framework` (Python)

| Surface | Status | Public Imports / Entrypoints |
| :--- | :--- | :--- |
| **App Factory & Config** | **Stable** | `autum.create_app`, `autum.AutumSettings`, `autum.configure_settings`, `autum.get_settings` |
| **Database & Repository** | **Stable** | `autum.database` (`Base`, `TimestampMixin`, `init_db`, `get_db`, `create_db_engine`, `normalize_database_url`), `autum.repositories.BaseRepository` |
| **Auth & RBAC** | **Stable** | `autum.auth.models` (`AbstractUserMixin`, `APIKeyMixin`, `RefreshTokenMixin`, `AuditLogMixin`), `autum.auth.deps` (`make_get_current_user`, `require_role`, `make_get_user_by_api_key`), `autum.auth.service.AuthService`, `autum.auth.router` (`create_auth_router`, `create_admin_router`, `create_api_v1_router`), `autum.auth.schemas` |
| **Security** | **Stable** | `autum.security` (`get_password_hash`, `verify_password`, `create_access_token`, `verify_access_token`, `HybridRateLimiter`, `rate_limit*`, `validate_image_file`) |
| **Storage, i18n & Observability** | **Stable** | `autum.storage` (`get_storage_service`, `StorageService`, drivers), `autum.i18n` (`t`, `load_translations`, `get_supported_locales`), `autum.observability.logging`, `autum.observability.audit.record_audit_event`, `autum.observability.logs_router.create_logs_router` |
| **Migrations & CLI** | **Stable** | `autum.migrations` (`configure_alembic_version_locations`, `get_version_locations`), `autum` CLI (`new`, `make:module`, `publish`, `migrate`, `rollback`, `key:generate`, `test`) |
| **Internal Helpers** | *Internal* | Private `_`-prefixed functions/classes, internal router helper functions, raw locale JSON structure |

### `@autum/stack-py-vue` (TypeScript / Vue 3)

| Surface | Status | Public Exports (from `@autum/stack-py-vue`) |
| :--- | :--- | :--- |
| **UI Components** | **Stable** | `BaseButton`, `BaseInput`, `BaseSelect`, `BaseDropdown`, `DeleteConfirmModal`, `ToastContainer` |
| **API Client** | **Stable** | `createApiClient`, `type ApiClientOptions` |
| **Pinia Stores** | **Stable** | `createAuthStore`, `useThemeStore`, `type AutumUser`, `type CreateAuthStoreOptions`, `type ThemeMode` |
| **Services & i18n** | **Stable** | `createLogger`, `toastService`, `createAutumI18n`, `deepMergeLocales`, `useI18n`, `t`, `getLocale`, `setLocale`, `isSupportedLocale`, `availableLocales` |
| **Internal Helpers** | *Internal* | Deep imports inside `@autum/stack-py-vue/dist/*` |

---

## 3. Step-by-Step Upgrade Workflow

### Step 1 — Update Package Dependencies

**Backend (`backend/requirements.txt` or `pyproject.toml`):**

```bash
# Pin to the target minor/major range, e.g. autum-framework>=1.1.0,<2.0.0
pip install -U "autum-framework>=1.1.0,<2.0.0"
```

**Frontend (`frontend/package.json`):**

```bash
cd frontend
npm update @autum/stack-py-vue
# Or install a specific version:
npm install @autum/stack-py-vue@^1.1.0
```

### Step 2 — Run Framework & Application Migrations

Because `backend/alembic/env.py` uses `configure_alembic_version_locations()`, framework migrations (`autum_0001_...`) and your application migrations (`backend/alembic/versions/`) run together without filename collisions:

```bash
autum migrate
# or inside backend/:
alembic upgrade head
```

### Step 3 — Refresh Published Assets (Only if Previously Published)

If you previously ran `autum publish --tag=locales` (or `emails`, `infra`), your local files override the framework defaults via deep-merge. You only need to re-publish if you want new upstream keys/templates:

```bash
# Preview/apply updated framework assets when desired:
autum publish --tag=locales --force
```

### Step 4 — Verify Compatibility & Security

```bash
make test
make lint
make security-check
```

Check test output for any `DeprecationWarning` emitted by `autum-framework` or console warnings from `@autum/stack-py-vue` so you can adopt replacements before the next major version.

---

## 4. Publishing New Framework Releases (Maintainers)

Each framework package is published from its own repository via SemVer Git tags (`vX.Y.Z`):

- **`autum-framework`** (`hafael/stack-py-framework` -> `packages/autum-framework/.github/workflows/release.yml`):
  1. Update the version in `pyproject.toml` (and `src/autum/__init__.py` if applicable).
  2. Tag and push `vX.Y.Z` in the `stack-py-framework` repository.
  3. GitHub Actions validates the tag against `pyproject.toml`, runs `ruff` and `pytest`, builds `.whl`/`.tar.gz`, publishes to PyPI (when `PYPI_API_TOKEN` is configured), and creates the GitHub Release.
- **`@autum/stack-py-vue`** (`hafael/stack-py-vue` -> `packages/autum-vue/.github/workflows/release.yml`):
  1. Update the version in `package.json`.
  2. Tag and push `vX.Y.Z` in the `stack-py-vue` repository.
  3. GitHub Actions validates the tag against `package.json`, runs `typecheck`, `test`, and `build`, packs the `.tgz`, publishes to npm (when `NPM_TOKEN` is configured), and creates the GitHub Release.

After publishing, update the submodule pointers, `CHANGELOG.md`, and `UPGRADE.md` in `autum-stack-py`.
