import json
from pathlib import Path

from cli.main import main


def _setup_mock_project(tmp_path: Path) -> None:
    (tmp_path / ".env-example").write_text(
        "ENV=development\nPROJECT_NAME=appname\nREPOSITORY=appname-repo\n"
        "DOMAIN=localhost\nSECRET_KEY=sua_chave_secreta_super_segura\n"
        "POSTGRES_DB=appname_db\nDATABASE_URL=postgresql://admin:secret@db:5432/appname_db\n"
        'VITE_PROJECT_NAME="Autum Stack Py"\n',
        encoding="utf-8",
    )
    manifest_dir = tmp_path / "frontend" / "public"
    manifest_dir.mkdir(parents=True)
    (manifest_dir / "manifest.json").write_text(
        json.dumps({"name": "Autum AppName", "short_name": "AppName", "description": "Old"}),
        encoding="utf-8",
    )
    (tmp_path / "frontend" / "package.json").write_text(
        json.dumps({"name": "app-frontend", "version": "0.1.0"}),
        encoding="utf-8",
    )


def test_key_generate_creates_env_and_updates_secret_key(tmp_path: Path):
    _setup_mock_project(tmp_path)

    rc = main(["--root", str(tmp_path), "key:generate"])
    assert rc == 0

    env_text = (tmp_path / ".env").read_text(encoding="utf-8")
    assert "SECRET_KEY=" in env_text
    assert "sua_chave_secreta_super_segura" not in env_text


def test_init_non_interactive_updates_env_manifest_and_package_json(tmp_path: Path):
    _setup_mock_project(tmp_path)

    rc = main([
        "--root", str(tmp_path),
        "init",
        "--yes",
        "--name", "Acme Rocket",
        "--domain", "rocket.acme.io",
        "--languages", "en,pt-BR",
    ])
    assert rc == 0

    env_text = (tmp_path / ".env").read_text(encoding="utf-8")
    assert "PROJECT_NAME=acme_rocket" in env_text
    assert "REPOSITORY=acme-rocket" in env_text
    assert "DOMAIN=rocket.acme.io" in env_text
    assert "FRONTEND_URL=https://rocket.acme.io" in env_text
    assert "POSTGRES_DB=acme_rocket_db" in env_text
    assert 'VITE_PROJECT_NAME="Acme Rocket"' in env_text
    assert "SUPPORTED_LANGUAGES=en,pt-BR" in env_text
    assert "sua_chave_secreta_super_segura" not in env_text

    manifest = json.loads((tmp_path / "frontend" / "public" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "Acme Rocket"
    assert manifest["short_name"] == "Acme Rocket"

    pkg = json.loads((tmp_path / "frontend" / "package.json").read_text(encoding="utf-8"))
    assert pkg["name"] == "acme-rocket-frontend"


def test_init_supports_mysql_and_mariadb(tmp_path: Path):
    _setup_mock_project(tmp_path)
    rc_mysql = main([
        "--root", str(tmp_path),
        "init",
        "--yes",
        "--name", "Shop App",
        "--db", "mysql",
    ])
    assert rc_mysql == 0
    env_mysql = (tmp_path / ".env").read_text(encoding="utf-8")
    assert "DB_ENGINE=mysql" in env_mysql
    assert "COMPOSE_PROFILES=mysql" in env_mysql
    assert "DATABASE_URL=mysql+pymysql://admin:secret@db:3306/shop_app_db" in env_mysql
    assert "MYSQL_DATABASE=shop_app_db" in env_mysql

    rc_maria = main([
        "--root", str(tmp_path),
        "init",
        "--yes",
        "--name", "Shop App",
        "--db", "mariadb",
    ])
    assert rc_maria == 0
    env_maria = (tmp_path / ".env").read_text(encoding="utf-8")
    assert "DB_ENGINE=mariadb" in env_maria
    assert "COMPOSE_PROFILES=mariadb" in env_maria
    assert "DATABASE_URL=mysql+pymysql://admin:secret@db:3306/shop_app_db" in env_maria
    assert "MARIADB_DATABASE=shop_app_db" in env_maria


def test_make_module_generates_fullstack_files_and_registers_routes(tmp_path: Path):
    backend_app = tmp_path / "backend" / "app"
    backend_app.mkdir(parents=True)
    (backend_app / "main.py").write_text(
        "app.include_router(auth.router)\n# [autum:routers]\n",
        encoding="utf-8",
    )

    router_dir = tmp_path / "frontend" / "src" / "router"
    router_dir.mkdir(parents=True)
    (router_dir / "index.ts").write_text(
        "routes: [\n    // [autum:routes]\n]\n",
        encoding="utf-8",
    )

    rc = main(["--root", str(tmp_path), "make:module", "BlogPost"])
    assert rc == 0

    assert (backend_app / "models_blog_post.py").exists()
    assert (backend_app / "schemas_blog_post.py").exists()
    assert (backend_app / "repositories" / "blog_post_repository.py").exists()
    assert (backend_app / "services" / "blog_post_service.py").exists()
    assert (backend_app / "routers" / "blog_post.py").exists()
    assert (backend_app / "tests" / "test_blog_post.py").exists()
    assert (tmp_path / "frontend" / "src" / "views" / "BlogPostsView.vue").exists()

    main_py = (backend_app / "main.py").read_text(encoding="utf-8")
    assert "app.include_router(blog_post_router.router)" in main_py

    router_ts = (router_dir / "index.ts").read_text(encoding="utf-8")
    assert "path: '/blog-posts'" in router_ts
    assert "BlogPostsView.vue" in router_ts


def test_make_module_api_only_skips_frontend(tmp_path: Path):
    backend_app = tmp_path / "backend" / "app"
    backend_app.mkdir(parents=True)
    (backend_app / "main.py").write_text("# [autum:routers]\n", encoding="utf-8")

    rc = main(["--root", str(tmp_path), "make:module", "Category", "--api-only"])
    assert rc == 0

    assert (backend_app / "routers" / "category.py").exists()
    assert not (tmp_path / "frontend" / "src" / "views" / "CategoriesView.vue").exists()

