FROM python:3.11-slim

WORKDIR /app

# Instala as dependências do sistema necessárias para o psycopg2 e Pillow
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Cria usuário não-root
RUN adduser --disabled-password --gecos "" appuser && chown -R appuser /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

LABEL description="FastAPI + SQLAlchemy + PostgreSQL Boilerplate API"

# Garante permissões de escrita para a pasta de uploads
RUN mkdir -p uploads/avatars \
    && chown -R appuser /app/uploads

# Muda para usuário não-root
USER appuser

# Expõe a porta que o FastAPI usará
EXPOSE 8000

# O comando real pode ser sobrescrito no docker-compose.yml
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
