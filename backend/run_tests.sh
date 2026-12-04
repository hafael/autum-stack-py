#!/bin/bash
# Script to run API tests inside Docker

echo "🚀 Iniciando bateria de testes da API..."

# Run pytest
docker compose exec api bash -c "export PYTHONPATH=/app && pytest app/tests -v"

# Capture exit code
RESULT=$?

if [ $RESULT -eq 0 ]; then
  echo "✅ Todos os testes passaram com sucesso!"
else
  echo "❌ Falha nos testes de integridade da API."
  exit $RESULT
fi
