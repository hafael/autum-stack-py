from app.database import SessionLocal
from app import models
from app.core.security import get_password_hash
import random
from datetime import date

def seed_users():
    db = SessionLocal()
    
    # Lista de nomes e sobrenomes para gerar dados variados
    first_names = ["Rafael", "Marina", "Bruno", "Beatriz", "Tiago", "Camila", "Felipe", "Larissa", "Gustavo", "Amanda", "Rodrigo", "Paola", "Marcelo", "Leticia", "André", "Bianca", "Ricardo", "Juliana", "Renato", "Fernanda"]
    last_names = ["Silva", "Santos", "Oliveira", "Souza", "Pereira", "Lima", "Carvalho", "Ferreira", "Ribeiro", "Almeida", "Costa", "Gomes", "Martins", "Araújo", "Melo", "Barbosa", "Teixeira", "Rocha", "Nascimento", "Cavalcanti"]
    # Mapeamento de estados e cidades reais
    location_data = [
        ("SP", "São Paulo"), ("SP", "Campinas"), ("SP", "Santos"),
        ("RJ", "Rio de Janeiro"), ("RJ", "Niterói"), ("RJ", "Petrópolis"),
        ("MG", "Belo Horizonte"), ("MG", "Uberlândia"), ("MG", "Ouro Preto"),
        ("PR", "Curitiba"), ("PR", "Londrina"),
        ("RS", "Porto Alegre"), ("RS", "Gramado"),
        ("SC", "Florianópolis"), ("SC", "Blumenau"),
        ("BA", "Salvador"), ("BA", "Porto Seguro"),
        ("PE", "Recife"), ("CE", "Fortaleza"), ("DF", "Brasília")
    ]
    
    # Elementos para usernames criativos baseados no tema MTV/Retro
    prefixes = ["Disk", "Vj", "VHS", "Tape", "Mix", "Retro", "Sound", "Clip", "Top", "Zapper", "Stereo", "Neon", "90s", "Master", "Cuca", "Gaze", "Sarah", "Sabrina", "Thunder", "Soninho"]
    suffixes = ["Master", "Collector", "Lover", "Fan", "Gamer", "Player", "Star", "Hunter", "Vibe", "Beat", "Rewind", "Forward", "Pause", "Tracking", "Signal", "Static", "Flicker", "Wave", "Groove", "Pulse"]
    
    print(f"Iniciando seed de 20 usuários fictícios com localizações reais e usernames criativos...")

    for i in range(20):
        fname = first_names[i]
        lname = last_names[random.randint(0, 19)]
        
        # Gera username criativo
        p = random.choice(prefixes)
        s = random.choice(suffixes)
        username = f"{p}{s}_{random.randint(100, 999)}".lower()
        email = f"{username}@example.com"
        
        # Seleciona localidade real
        state, city = location_data[i % len(location_data)]
        
        # Verifica se já existe
        existing = db.query(models.User).filter((models.User.username == username) | (models.User.email == email)).first()
        if existing:
            continue

        user = models.User(
            username=username,
            email=email,
            password_hash=get_password_hash("password123"), # Senha padrão para todos
            full_name=f"{fname} {lname}",
            date_of_birth=date(random.randint(1980, 2005), random.randint(1, 12), random.randint(1, 28)),
            state=state,
            city=city,
            avatar_url=None,
            role="user"
        )
        db.add(user)

    try:
        db.commit()
        print("Seed de usuários concluído com sucesso!")
    except Exception as e:
        db.rollback()
        print(f"Erro ao realizar seed de usuários: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_users()
