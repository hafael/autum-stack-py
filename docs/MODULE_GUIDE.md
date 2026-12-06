# Module & CRUD Architecture Guide

Autum Stack Py follows a layered architecture inspired by Laravel's convention-over-configuration approach. Every resource follows the same predictable pipeline:

```text
Model -> Migration -> Schema -> Repository -> Service -> Router -> View -> Tests
```

## Quick Scaffolding with `autum make:module`

Generate a complete full-stack CRUD module in one command:

```bash
python3 ./autum make:module Note
```

Or generate only the backend API layers:

```bash
python3 ./autum make:module Note --api-only
```

### Generated Files

| Layer | Path | Responsibility |
| :--- | :--- | :--- |
| **Model** | `backend/app/models_note.py` | SQLAlchemy 2.0 ORM model inheriting from `Base` |
| **Schema** | `backend/app/schemas_note.py` | Pydantic v2 request/response schemas |
| **Repository** | `backend/app/repositories/note_repository.py` | Data access extending `BaseRepository` |
| **Service** | `backend/app/services/note_service.py` | Business logic & ownership validation |
| **Router** | `backend/app/routers/note.py` | FastAPI REST endpoints (`/notes`) |
| **Backend Test** | `backend/app/tests/test_note.py` | Pytest CRUD integration test |
| **Frontend View** | `frontend/src/views/NotesView.vue` | Vue 3 CRUD page (omitted with `--api-only`) |

The generator automatically registers:
- The FastAPI router in `backend/app/main.py` at `# [autum:routers]`.
- The Vue Router route in `frontend/src/router/index.ts` at `// [autum:routes]`.

### Creating the Database Migration

After customizing the generated model fields:

```bash
docker compose exec api alembic revision --autogenerate -m "add notes table"
python3 ./autum migrate
```
