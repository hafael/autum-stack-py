import secrets
import os
import sys

def update_secret_key():
    env_path = ".env"
    if not os.path.exists(env_path):
        print(f"Erro: Arquivo {env_path} não encontrado.")
        sys.exit(1)

    new_key = secrets.token_hex(32)
    
    with open(env_path, "r") as f:
        lines = f.readlines()

    found = False
    with open(env_path, "w") as f:
        for line in lines:
            if line.startswith("SECRET_KEY="):
                f.write(f"SECRET_KEY={new_key}\n")
                found = True
            else:
                f.write(line)
        
        if not found:
            f.write(f"\nSECRET_KEY={new_key}\n")

    print(f"✔ SECRET_KEY atualizada com sucesso em {env_path}")

if __name__ == "__main__":
    update_secret_key()
