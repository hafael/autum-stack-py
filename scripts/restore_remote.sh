#!/bin/bash

# Script para automatizar o upload e restauração remota
# Uso: ./scripts/restore_remote.sh <IP_DA_VM> <CAMINHO_LOCAL_DO_BACKUP> [CAMINHO_DA_CHAVE_SSH]

VM_IP=$1
LOCAL_FILE=$2
SSH_KEY=$3
VM_USER="appuser"
REMOTE_PATH="/app/autum-appname"

if [ -z "$VM_IP" ] || [ -z "$LOCAL_FILE" ]; then
    echo "Erro: Parâmetros insuficientes."
    echo "Uso: $0 <IP_DA_VM> <CAMINHO_LOCAL_DO_BACKUP> [CAMINHO_DA_CHAVE_SSH]"
    exit 1
fi

SSH_OPTS=""
if [ ! -z "$SSH_KEY" ]; then
    SSH_OPTS="-i $SSH_KEY"
fi

FILENAME=$(basename "$LOCAL_FILE")

echo "--- 1. Enviando Backup para a VM ---"
scp $SSH_OPTS "$LOCAL_FILE" $VM_USER@$VM_IP:$REMOTE_PATH/backups/

if [ $? -ne 0 ]; then
    echo "❌ Erro ao enviar arquivo para a VM."
    exit 1
fi

echo "--- 2. Iniciando Restauração Remota (Interativo) ---"
ssh $SSH_OPTS -t $VM_USER@$VM_IP "cd $REMOTE_PATH && docker compose -f docker-compose.prod.yml exec api python3 manage_backup.py restore backups/$FILENAME"

if [ $? -eq 0 ]; then
    echo "✅ Restauração concluída com sucesso!"
else
    echo "❌ Erro durante a restauração remota."
fi
