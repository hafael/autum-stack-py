from app.database import SessionLocal
from app import models
from sqlalchemy import func

def normalize():
    db = SessionLocal()
    print("--- Normalizando nomes de usuários para lowercase ---")
    
    users = db.query(models.User).all()
    count = 0
    
    for user in users:
        lower_name = user.username.strip().lower()
        if user.username != lower_name:
            # Verifica se haveria conflito se o nome for alterado
            # (Raro, mas importante se houver 'Rafael' e 'rafael')
            exists = db.query(models.User).filter(
                models.User.username == lower_name, 
                models.User.id != user.id
            ).first()
            
            if not exists:
                print(f"Atualizando: {user.username} -> {lower_name}")
                user.username = lower_name
                count += 1
            else:
                print(f"⚠️ CONFLITO: Não foi possível normalizar '{user.username}' pois '{lower_name}' já existe.")

    db.commit()
    print(f"--- Processo concluído! {count} usuários atualizados. ---")
    db.close()

if __name__ == "__main__":
    normalize()
