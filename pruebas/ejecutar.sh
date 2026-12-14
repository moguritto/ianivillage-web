#!/bin/sh
# Lanza todas las pruebas de la web:  sh pruebas/ejecutar.sh
set -e
cd "$(dirname "$0")/.."
python3 pruebas/comprobar.py
if node -e "require('playwright')" 2>/dev/null; then
  node pruebas/navegador.cjs
else
  echo "Playwright no está instalado: se omite la prueba en navegador (npm install -g playwright)."
fi
