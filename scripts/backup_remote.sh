#!/bin/bash

# Script to automate remote backup and download
# Usage: ./scripts/backup_remote.sh <VM_IP> [SSH_KEY_PATH]

VM_IP=$1
SSH_KEY=$2
VM_USER="${VM_USER:-appuser}"

if [ -f .env ]; then
    ENV_REPO=$(grep -E '^REPOSITORY=' .env | head -n1 | cut -d'=' -f2- | tr -d '"' | tr -d "'")
fi
REMOTE_PATH="${REMOTE_PATH:-/app/${ENV_REPO:-app-boilerplate}}"

if [ -z "$VM_IP" ]; then
    echo "Error: Provide the VM IP address."
    echo "Usage: $0 <VM_IP> [SSH_KEY_PATH]"
    exit 1
fi

SSH_OPTS="-o StrictHostKeyChecking=accept-new"
if [ ! -z "$SSH_KEY" ]; then
    SSH_OPTS="$SSH_OPTS -i $SSH_KEY"
fi

echo "--- 1. Requesting Remote Backup on VM ($VM_IP) ---"

# Run the backup and capture ONLY the line containing the generated filename
LOG_FILE=".backup_res.tmp"
ssh $SSH_OPTS $VM_USER@$VM_IP "cd $REMOTE_PATH && docker compose -f docker-compose.prod.yml exec api python3 scripts/manage_backup.py backup" | tee $LOG_FILE

FILENAME=$(grep "✅ Backup completed" $LOG_FILE | grep -o 'backup_.*\.tar\.gz')
rm -f $LOG_FILE

if [ -z "$FILENAME" ]; then
    echo "❌ Error: Could not capture the generated backup filename."
    exit 1
fi

echo "--- 2. Downloading Backup ---"
mkdir -p local_backups
# Strip 'backups/' prefix if present so SCP works from the host
CLEAN_FILENAME=$(basename $FILENAME)

scp $SSH_OPTS $VM_USER@$VM_IP:$REMOTE_PATH/backups/$CLEAN_FILENAME ./local_backups/

if [ $? -eq 0 ]; then
    echo "✅ Success! Backup saved to: ./local_backups/$CLEAN_FILENAME"
else
    echo "❌ Error downloading file via SCP. Check permissions on the 'backups' directory on the VM."
fi
