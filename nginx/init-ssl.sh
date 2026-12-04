#!/bin/bash
# Script para inicializar certificados SSL via Let's Encrypt (Certbot) em produção
set -e

if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
fi

if [ -z "$DOMAIN" ] || [ -z "$CERTBOT_EMAIL" ]; then
  echo "❌ Defina DOMAIN e CERTBOT_EMAIL no arquivo .env antes de executar."
  exit 1
fi

DATA_PATH="./data/certbot"
RSA_KEY_SIZE=4096

echo "### Criando certificado temporário para $DOMAIN ###"
mkdir -p "$DATA_PATH/conf/live/$DOMAIN"
docker compose -f docker-compose.prod.yml run --rm --entrypoint "\
  openssl req -x509 -nodes -newkey rsa:$RSA_KEY_SIZE -days 1 \
    -keyout '/etc/letsencrypt/live/$DOMAIN/privkey.pem' \
    -out '/etc/letsencrypt/live/$DOMAIN/fullchain.pem' \
    -subj '/CN=localhost'" certbot

echo "### Subindo Nginx ###"
docker compose -f docker-compose.prod.yml up --force-recreate -d nginx

echo "### Removendo certificado temporário ###"
docker compose -f docker-compose.prod.yml run --rm --entrypoint "\
  rm -Rf /etc/letsencrypt/live/$DOMAIN && \
  rm -Rf /etc/letsencrypt/archive/$DOMAIN && \
  rm -Rf /etc/letsencrypt/renewal/$DOMAIN.conf" certbot

echo "### Solicitando certificado Let's Encrypt para $DOMAIN ###"
docker compose -f docker-compose.prod.yml run --rm --entrypoint "\
  certbot certonly --webroot -w /var/www/certbot \
    --email $CERTBOT_EMAIL \
    -d $DOMAIN \
    --rsa-key-size $RSA_KEY_SIZE \
    --agree-tos \
    --no-eff-email \
    --force-renewal" certbot

echo "### Recarregando Nginx ###"
docker compose -f docker-compose.prod.yml exec nginx nginx -s reload
echo "✅ SSL configurado com sucesso para $DOMAIN!"
