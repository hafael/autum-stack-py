#!/bin/bash

# Script to automate remote backup upload and restore
# Usage: ./scripts/restore_remote.sh <VM_IP> <LOCAL_BACKUP_PATH> [SSH_KEY_PATH]

VM_IP=$1
LOCAL_FILE=$2
SSH_KEY=$3
VM_USER="${VM_USER:-appuser}"

if [ -f .env ]; then
    ENV_REPO=$(grep -E '^REPOSITORY=' .env | head -n1 | cut -d'=' -f2- | tr -d '"' | tr -d "'")
fi
REMOTE_PATH="${REMOTE_PATH:-/app/${ENV_REPO:-app-boilerplate}}"

if [ -z "$VM_IP" ] || [ -z "$LOCAL_FILE" ]; then
    echo "Error: Missing required arguments."
    echo "Usage: $0 <VM_IP> <LOCAL_BACKUP_PATH> [SSH_KEY_PATH]"
    exit 1
fi

SSH_OPTS=""
if [ ! -z "$SSH_KEY" ]; then
    SSH_OPTS="-i $SSH_KEY"
fi

FILENAME=$(basename "$LOCAL_FILE")

echo "--- 1. Uploading Backup to VM ---"
scp $SSH_OPTS "$LOCAL_FILE" $VM_USER@$VM_IP:$REMOTE_PATH/backups/

if [ $? -ne 0 ]; then
    echo "❌ Error uploading file to the VM."
    exit 1
fi

echo "--- 2. Starting Remote Restore (Interactive) ---"
ssh $SSH_OPTS -t $VM_USER@$VM_IP "cd $REMOTE_PATH && docker compose -f docker-compose.prod.yml exec api python3 scripts/manage_backup.py restore backups/$FILENAME"

if [ $? -eq 0 ]; then
    echo "✅ Restore completed successfully!"
else
    echo "❌ Error during remote restore."
fi
