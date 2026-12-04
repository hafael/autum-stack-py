import asyncio
import os
import sys

# Adiciona o diretório atual ao path para importar os módulos
sys.path.append(os.getcwd())

from app.database import SessionLocal
from app import models
from app.core import security
from app.core.config import settings


async def run_seed():
    db = SessionLocal()
    try:
        print(f"--- INICIANDO MASTER SEED: {settings.PROJECT_NAME} ---")

        # 1. Criar Usuário Superadmin
        super_user = (
            db.query(models.User)
            .filter(models.User.username == "superadmin")
            .first()
        )
        if not super_user:
            super_user = models.User(
                username="superadmin",
                email="superadmin@example.com",
                password_hash=security.get_password_hash(settings.SUPERADMIN_PASSWORD),
                role="superadmin",
                full_name="Super Administrador",
            )
            db.add(super_user)
            print("✔ Superadmin criado.")
        else:
            super_user.role = "superadmin"
            super_user.password_hash = security.get_password_hash(
                settings.SUPERADMIN_PASSWORD
            )
            print("✔ Superadmin atualizado via ENV.")

        # 2. Criar Usuário Admin
        admin_user = (
            db.query(models.User).filter(models.User.username == "admin").first()
        )
        if not admin_user:
            admin_user = models.User(
                username="admin",
                email="admin@example.com",
                password_hash=security.get_password_hash(settings.ADMIN_PASSWORD),
                role="admin",
                full_name="Administrador do Sistema",
            )
            db.add(admin_user)
            print("✔ Admin criado.")
        else:
            admin_user.role = "admin"
            admin_user.password_hash = security.get_password_hash(
                settings.ADMIN_PASSWORD
            )
            print("✔ Admin atualizado via ENV.")

        db.commit()
        print("✔ Seed concluído com sucesso!")

    except Exception as e:
        print(f"❌ Erro: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(run_seed())
