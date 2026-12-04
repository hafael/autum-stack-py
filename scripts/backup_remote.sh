#!/bin/bash

# Script para automatizar o backup remoto e download
# Uso: ./scripts/backup_remote.sh <IP_DA_VM> [CAMINHO_DA_CHAVE_SSH]

VM_IP=$1
SSH_KEY=$2
VM_USER="appuser"
REMOTE_PATH="/app/autum-appname"

if [ -z "$VM_IP" ]; then
    echo "Erro: Forneça o IP da VM."
    echo "Uso: $0 <IP_DA_VM> [CAMINHO_DA_CHAVE_SSH]"
    exit 1
fi

SSH_OPTS="-o StrictHostKeyChecking=accept-new"
if [ ! -z "$SSH_KEY" ]; then
    SSH_OPTS="$SSH_OPTS -i $SSH_KEY"
fi

echo "--- 1. Solicitando Backup Remoto na VM ($VM_IP) ---"

# Executa o backup e captura APENAS a linha que contém o nome do arquivo
LOG_FILE=".backup_res.tmp"
ssh $SSH_OPTS $VM_USER@$VM_IP "cd $REMOTE_PATH && docker compose -f docker-compose.prod.yml exec api python3 manage_backup.py backup" | tee $LOG_FILE

FILENAME=$(grep "✅ Backup concluído" $LOG_FILE | grep -o 'backup_.*\.tar\.gz')
rm -f $LOG_FILE

if [ -z "$FILENAME" ]; then
    echo "❌ Erro: Não foi possível capturar o nome do arquivo gerado."
    exit 1
fi

echo "--- 2. Iniciando Download do Backup ---"
mkdir -p local_backups
# Remove o prefixo 'backups/' se existir para o SCP funcionar no host
CLEAN_FILENAME=$(basename $FILENAME)

scp $SSH_OPTS $VM_USER@$VM_IP:$REMOTE_PATH/backups/$CLEAN_FILENAME ./local_backups/

if [ $? -eq 0 ]; then
    echo "✅ Sucesso! O arquivo está em: ./local_backups/$CLEAN_FILENAME"
else
    echo "❌ Erro no download do arquivo via SCP. Verifique as permissões da pasta 'backups' na VM."
fi
