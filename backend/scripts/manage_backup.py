import datetime
import os
import shutil
import subprocess
import sys
import tarfile

# Configuration from environment variables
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
        print(f"❌ Command failed: {e.stderr}")
        raise e


def backup():
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"backup_{timestamp}.tar.gz"
    temp_dir = f"temp_backup_{timestamp}"
    os.makedirs(temp_dir, exist_ok=True)
    if not os.path.exists(BACKUP_DIR):
        os.makedirs(BACKUP_DIR, exist_ok=True)
        # Full permissions so the host can read/write via SCP
        os.chmod(BACKUP_DIR, 0o777)

    print(f"--- Starting Backup: {backup_filename} ---")

    try:
        # 1. Database dump
        print("1/3: Dumping database...")
        dump_path = os.path.join(temp_dir, "database.sql")
        # Use PGPASSWORD for non-interactive automation
        run_command(f"PGPASSWORD='{DB_PASSWORD}' pg_dump -h {DB_HOST} -U {DB_USER} {DB_NAME} > {dump_path}")

        # 2. Copy uploads directory
        print("2/3: Preparing media files...")
        if os.path.exists(UPLOADS_DIR):
            shutil.copytree(UPLOADS_DIR, os.path.join(temp_dir, "uploads"))

        # 3. Copy .env (if present)
        if os.path.exists(ENV_FILE):
            shutil.copy2(ENV_FILE, os.path.join(temp_dir, "env_backup"))

        # 4. Compress archive
        print("3/3: Compressing archive...")
        full_backup_path = os.path.join(BACKUP_DIR, backup_filename)
        with tarfile.open(full_backup_path, "w:gz") as tar:
            tar.add(temp_dir, arcname=os.path.basename(temp_dir))

        # 5. Adjust file permissions so the host can download it
        os.chmod(full_backup_path, 0o644)

        print(f"✅ Backup completed successfully: {full_backup_path}")

    finally:
        # Clean up temporary directory
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)


def restore(backup_path):
    if not os.path.exists(backup_path):
        print(f"❌ Error: Backup file not found at {backup_path}")
        return

    print(f"--- Starting Restore: {backup_path} ---")
    confirm = input("WARNING: This will overwrite all current database records and media files. Continue? (y/N): ")
    if confirm.lower() != "y":
        print("Operation cancelled.")
        return

    temp_dir = "temp_restore"
    if os.path.exists(temp_dir):
        shutil.rmtree(temp_dir)
    os.makedirs(temp_dir)

    try:
        # 1. Extract backup
        print("1/4: Extracting archive...")
        with tarfile.open(backup_path, "r:gz") as tar:
            tar.extractall(path=temp_dir)

        # The tarball extracts into a temp_backup_... subfolder
        extracted_content = os.path.join(temp_dir, os.listdir(temp_dir)[0])

        # 2. Restore database
        print("2/4: Resetting and restoring database...")
        sql_file = os.path.join(extracted_content, "database.sql")

        # Clean database schema
        clean_sql = "DROP SCHEMA public CASCADE; CREATE SCHEMA public;"
        run_command(f"PGPASSWORD='{DB_PASSWORD}' psql -h {DB_HOST} -U {DB_USER} -d {DB_NAME} -c \"{clean_sql}\"")

        # Import SQL dump
        run_command(f"PGPASSWORD='{DB_PASSWORD}' psql -h {DB_HOST} -U {DB_USER} -d {DB_NAME} < {sql_file}")

        # 3. Restore media files
        print("3/4: Restoring media files (uploads)...")
        backup_uploads = os.path.join(extracted_content, "uploads")
        if os.path.exists(backup_uploads):
            # Clear contents instead of removing the mount point directory itself
            for item in os.listdir(UPLOADS_DIR):
                item_path = os.path.join(UPLOADS_DIR, item)
                if os.path.isfile(item_path) or os.path.islink(item_path):
                    os.unlink(item_path)
                elif os.path.isdir(item_path):
                    shutil.rmtree(item_path)

            # Copy backup contents into UPLOADS_DIR
            for item in os.listdir(backup_uploads):
                s = os.path.join(backup_uploads, item)
                d = os.path.join(UPLOADS_DIR, item)
                if os.path.isdir(s):
                    shutil.copytree(s, d)
                else:
                    shutil.copy2(s, d)

        # 4. Fix permissions
        print("4/4: Updating directory permissions...")
        run_command(f"chown -R appuser:appuser {UPLOADS_DIR}")
        run_command(f"chmod -R 755 {UPLOADS_DIR}")

        print("✅ Restore completed successfully!")

    except Exception as e:
        print(f"❌ Critical error during restore: {e}")
    finally:
        if os.path.exists(temp_dir):
            shutil.rmtree(temp_dir)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python manage_backup.py [backup|restore <file_path>]")
    else:
        action = sys.argv[1]
        if action == "backup":
            backup()
        elif action == "restore" and len(sys.argv) > 2:
            restore(sys.argv[2])
        else:
            print("Invalid action or missing file path.")
