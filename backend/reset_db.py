from sqlalchemy import text
from app.database import SessionLocal, engine
from app.models import Base
import sys

def reset_db():
    print("--- INICIANDO RESET DO BANCO DE DADOS ---")
    db = SessionLocal()
    try:
        # 1. Drop all tables managed by SQLAlchemy models
        # Nota: Isso não remove a tabela alembic_version
        print("Removendo tabelas conhecidas...")
        Base.metadata.drop_all(bind=engine)
        
        # 2. Drop alembic_version manually to ensure a clean state
        print("Limpando metadados de migração...")
        db.execute(text("DROP TABLE IF EXISTS alembic_version"))
        db.commit()
        
        print("✔ Banco de dados limpo com sucesso!")
        print("\nPróximos passos:")
        print("1. Rode as migrações: alembic upgrade head")
        print("2. Rode os seeds desejados.")
        
    except Exception as e:
        print(f"❌ Erro ao resetar banco: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    force = "--force" in sys.argv
    if force:
        reset_db()
    else:
        try:
            confirm = input("Isso apagará TODOS os dados. Tem certeza? (s/N): ")
            if confirm.lower() == 's':
                reset_db()
            else:
                print("Operação cancelada.")
        except EOFError:
            print("Erro: Não foi possível ler entrada do usuário. Use o parâmetro --force para resetar via script.")
            sys.exit(1)
