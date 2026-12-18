#!/usr/bin/env bash
# Pasa TODAS las comprobaciones del proyecto y dice cuáles fallan.
#
# Existe porque la suite eran ocho cosas sueltas sin lanzador, así que pasarlas dependía de
# acordarse de las ocho. En un proyecto cuyo fallo característico NO lanza excepción —un
# número que sale mal y nadie protesta—, saltarse una prueba es exactamente no enterarse.
#
# NO se para en la primera que falla, a propósito: cuando algo se rompe interesa la lista
# entera de un tirón, no ir descubriéndolas de una en una.
set -uo pipefail
cd "$(dirname "$0")"

PY=./venv/bin/python
[ -x "$PY" ] || PY=python3

fallos=""
n_fallos=0

pasa() {  # pasa <etiqueta> <comando...>
  local etiqueta="$1"; shift
  printf '  %-26s ' "$etiqueta"
  local salida
  if salida=$("$@" 2>&1); then
    echo "OK"
  else
    echo "FALLA"
    # La salida solo se enseña cuando falla: en verde, ocho bloques de texto esconden
    # justo lo que se ha venido a mirar.
    printf '%s\n' "$salida" | sed 's/^/      │ /'
    fallos="$fallos $etiqueta"
    n_fallos=$((n_fallos + 1))
  fi
}

echo "Pruebas de Python"
for t in test_*.py; do pasa "$t" "$PY" "$t"; done

echo "Pruebas de JavaScript"
pasa "test_vad.cjs" node test_vad.cjs

echo "Compilación del frontend"
# `tsc -b` va dentro del build: es la única comprobación estática que hay.
pasa "npm run build" bash -c 'cd dashboard/frontend && npm run build'

echo
if [ "$n_fallos" -eq 0 ]; then
  echo "Todo en verde."
  exit 0
fi
echo "Fallan $n_fallos:$fallos"
exit 1
