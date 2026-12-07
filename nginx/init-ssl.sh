#!/bin/bash
# Script to initialize Let's Encrypt (Certbot) SSL certificates in production
set -e

if [ -f .env ]; then
  export $(grep -v '^#' .env | xargs)
fi

if [ -z "$DOMAIN" ] || [ -z "$CERTBOT_EMAIL" ]; then
  echo "❌ Set DOMAIN and CERTBOT_EMAIL in .env before running."
  exit 1
fi

DATA_PATH="./data/certbot"
RSA_KEY_SIZE=4096

echo "### Creating temporary certificate for $DOMAIN ###"
mkdir -p "$DATA_PATH/conf/live/$DOMAIN"
docker compose -f docker-compose.prod.yml run --rm --entrypoint "\
  openssl req -x509 -nodes -newkey rsa:$RSA_KEY_SIZE -days 1 \
    -keyout '/etc/letsencrypt/live/$DOMAIN/privkey.pem' \
    -out '/etc/letsencrypt/live/$DOMAIN/fullchain.pem' \
    -subj '/CN=localhost'" certbot

echo "### Starting Nginx ###"
docker compose -f docker-compose.prod.yml up --force-recreate -d nginx

echo "### Removing temporary certificate ###"
docker compose -f docker-compose.prod.yml run --rm --entrypoint "\
  rm -Rf /etc/letsencrypt/live/$DOMAIN && \
  rm -Rf /etc/letsencrypt/archive/$DOMAIN && \
  rm -Rf /etc/letsencrypt/renewal/$DOMAIN.conf" certbot

echo "### Requesting Let's Encrypt certificate for $DOMAIN ###"
docker compose -f docker-compose.prod.yml run --rm --entrypoint "\
  certbot certonly --webroot -w /var/www/certbot \
    --email $CERTBOT_EMAIL \
    -d $DOMAIN \
    --rsa-key-size $RSA_KEY_SIZE \
    --agree-tos \
    --no-eff-email \
    --force-renewal" certbot

echo "### Reloading Nginx ###"
docker compose -f docker-compose.prod.yml exec nginx nginx -s reload
echo "✅ SSL configured successfully for $DOMAIN!"
