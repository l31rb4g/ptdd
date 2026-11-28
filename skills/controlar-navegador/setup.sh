#!/usr/bin/env bash
# Instala as dependências da skill: cria o venv em env/ e baixa o Chromium.
set -euo pipefail

DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
PY="${PYTHON:-python3}"

if ! command -v "$PY" >/dev/null 2>&1; then
  echo "ERRO: '$PY' não encontrado. Instale o Python 3 e tente de novo." >&2
  exit 1
fi

echo "==> criando venv em $DIR/env"
if ! "$PY" -m venv "$DIR/env"; then
  echo "ERRO: não consegui criar o venv." >&2
  echo "No Debian/Ubuntu, instale o pacote python3-venv." >&2
  exit 1
fi

"$DIR/env/bin/python" -m pip install --upgrade pip
"$DIR/env/bin/python" -m pip install -r "$DIR/requirements.txt"

echo "==> baixando o Chromium do Playwright"
"$DIR/env/bin/python" -m playwright install chromium

echo
echo "Pronto. Teste com:"
echo "  $DIR/env/bin/python $DIR/navegador.py status"
