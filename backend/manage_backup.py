import os
import sys
import subprocess
import datetime
import shutil
import tarfile

# Configurações a partir de variáveis de ambiente
DB_HOST = "db"
DB_USER = os.getenv("POSTGRES_USER", "admin")
DB_NAME = os.getenv("POSTGRES_DB", "app_db")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "secret")

UPLOADS_DIR = "/app/uploads"
BACKUP_DIR = "/app/backups"
ENV_FILE = "/app/.env"

def run_command(command, shell=True):
    try:
        subprocess.run(command, shell=shell, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao executar comando: {e.stderr}")
        raise e

def backup():
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"backup_{timestamp}.tar.gz"
    temp_dir = f"temp_backup_{timestamp}"
    os.makedirs(temp_dir, exist_ok=True)
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR, exist_ok=True)
        # Permissões totais para o host conseguir ler/escrever via SCP
        os.chmod(BACKUP_DIR, 0o777)

    print(f"--- Iniciando Backup: {backup_filename} ---")

    try:
        # 1. Dump do Banco de Dados
        print("1/3: Realizando dump do banco de dados...")
        dump_path = os.path.join(temp_dir, "database.sql")
        # Usamos PGPASSWORD para automação sem prompt
        run_command(f"PGPASSWORD='{DB_PASSWORD}' pg_dump -h {DB_HOST} -U {DB_USER} {DB_NAME} > {dump_path}")

        # 2. Copiar diretório de uploads
        print("2/3: Preparando arquivos de mídia...")
        if os.path.exists(UPLOADS_DIR):
            shutil.copytree(UPLOADS_DIR, os.path.join(temp_dir, "uploads"))

        # 3. Copiar .env (se existir)
        if os.path.exists(ENV_FILE):
            shutil.copy2(ENV_FILE, os.path.join(temp_dir, "env_backup"))

        # 4. Comprimir tudo
        print("3/3: Comprimindo arquivos...")
        full_backup_path = os.path.join(BACKUP_DIR, backup_filename)
        with tarfile.open(full_backup_path, "w:gz") as tar:
            tar.add(temp_dir, arcname=os.path.basename(temp_dir))

        # 5. Ajustar permissão do arquivo para o host conseguir baixar
        os.chmod(full_backup_path, 0o644)

        print(f"✅ Backup concluído com sucesso: {full_backup_path}")

    finally:
        # Limpar diretório temporário
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)

def restore(backup_path):
    if not os.path.exists(backup_path):
        print(f"❌ Erro: Arquivo de backup não encontrado em {backup_path}")
        return

    print(f"--- Iniciando Restauração: {backup_path} ---")
    confirm = input("ATENÇÃO: Isso apagará todos os dados atuais do banco e mídias. Continuar? (s/N): ")
    if confirm.lower() != 's':
        print("Operação cancelada.")
        return

    temp_dir = "temp_restore"
    if os.path.exists(temp_dir): shutil.rmtree(temp_dir)
    os.makedirs(temp_dir)

    try:
        # 1. Extrair backup
        print("1/4: Extraindo arquivos...")
        with tarfile.open(backup_path, "r:gz") as tar:
            tar.extractall(path=temp_dir)
        
        # O tar extrai para uma subpasta temp_backup_...
        extracted_content = os.path.join(temp_dir, os.listdir(temp_dir)[0])

        # 2. Restaurar Banco de Dados
        print("2/4: Resetando e restaurando banco de dados...")
        sql_file = os.path.join(extracted_content, "database.sql")
        
        # Limpar o banco
        clean_sql = "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
        run_command(f"PGPASSWORD='{DB_PASSWORD}' psql -h {DB_HOST} -U {DB_USER} -d {DB_NAME} -c \"{clean_sql}\"")
        
        # Importar o dump
        run_command(f"PGPASSWORD='{DB_PASSWORD}' psql -h {DB_HOST} -U {DB_USER} -d {DB_NAME} < {sql_file}")

        # 3. Restaurar Mídias
        print("3/4: Restaurando mídias (uploads)...")
        backup_uploads = os.path.join(extracted_content, "uploads")
        if os.path.exists(backup_uploads):
            # Em vez de rmtree no diretório (que é um mount point), limpamos o conteúdo
            for item in os.listdir(UPLOADS_DIR):
                item_path = os.path.join(UPLOADS_DIR, item)
                if os.path.isfile(item_path) or os.path.islink(item_path):
                    os.unlink(item_path)
                elif os.path.isdir(item_path):
                    shutil.rmtree(item_path)
            
            # Copia o conteúdo da pasta de backup para o UPLOADS_DIR
            for item in os.listdir(backup_uploads):
                s = os.path.join(backup_uploads, item)
                d = os.path.join(UPLOADS_DIR, item)
                if os.path.isdir(s):
                    shutil.copytree(s, d)
                else:
                    shutil.copy2(s, d)

        # 4. Ajustar Permissões
        print("4/4: Ajustando permissões de diretório...")
        run_command(f"chown -R appuser:appuser {UPLOADS_DIR}")
        run_command(f"chmod -R 755 {UPLOADS_DIR}")

        print("✅ Restauração finalizada com sucesso!")

    except Exception as e:
        print(f"❌ Erro crítico durante restauração: {e}")
    finally:
        if os.path.exists(temp_dir): shutil.rmtree(temp_dir)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python manage_backup.py [backup|restore <caminho_do_arquivo>]")
    else:
        action = sys.argv[1]
        if action == "backup":
            backup()
        elif action == "restore" and len(sys.argv) > 2:
            restore(sys.argv[2])
        else:
            print("Ação inválida ou caminho do arquivo não fornecido.")
