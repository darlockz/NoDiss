#!/bin/sh
# Activa (o desactiva) el reparto de modelos: 4B para manejar el equipo, 9B para programar.
#   sudo sh scripts/enable-model-split.sh          activa
#   sudo sh scripts/enable-model-split.sh off      vuelve a solo el modelo principal
# Requiere el modelo de 4B en models/ del repositorio o ya en /var/lib/nodiss/models.
set -eu
[ "$(id -u)" = 0 ] || { echo "Ejecuta con sudo" >&2; exit 1; }
HERE=$(cd "$(dirname "$0")/.." && pwd)
MODELS=/var/lib/nodiss/models
ENV=/etc/nodiss/llm.env
TOML=/etc/nodiss/nodiss.toml
SMALL=Qwen3.5-4B-Q4_K_M
BIG=Qwen3.5-9B-Q4_K_M

set_env() { # clave valor
  if grep -q "^$1=" "$ENV"; then sed -i "s|^$1=.*|$1=$2|" "$ENV"; else echo "$1=$2" >> "$ENV"; fi
}
set_llm() { # clave valor (dentro de [llm] en nodiss.toml); valor vacío = quitar la clave
  python3 - "$TOML" "$1" "$2" <<'PY'
import re, sys
path, key, value = sys.argv[1:4]
lines = open(path).read().splitlines()
out, in_llm, done = [], False, False
for line in lines:
    if line.strip().startswith("["):
        if in_llm and not done and value:
            out.append(f'{key} = "{value}"'); done = True
        in_llm = line.strip() == "[llm]"
    if in_llm and re.match(rf"\s*{key}\s*=", line):
        if value and not done:
            out.append(f'{key} = "{value}"'); done = True
        continue
    out.append(line)
if in_llm and not done and value:
    out.append(f'{key} = "{value}"')
open(path, "w").write("\n".join(out) + "\n")
PY
}

cp -n "$TOML" "$TOML.antes-del-reparto" 2>/dev/null || true
if [ "${1:-on}" = off ]; then
  set_env NODISS_ROUTER 0
  set_llm model ""
  set_llm code_model ""
  echo "Reparto desactivado: se usa solo $BIG."
else
  [ -f "$MODELS/$BIG.gguf" ] || { echo "Falta $MODELS/$BIG.gguf" >&2; exit 1; }
  if [ ! -f "$MODELS/$SMALL.gguf" ]; then
    [ -f "$HERE/models/$SMALL.gguf" ] || { echo "Falta el modelo de 4B: $HERE/models/$SMALL.gguf" >&2; exit 1; }
    install -o nodiss-llm -g nodiss-llm -m 644 "$HERE/models/$SMALL.gguf" "$MODELS/$SMALL.gguf"
  fi
  set_env NODISS_ROUTER 1
  set_llm model "$SMALL"
  set_llm code_model "$BIG"
  echo "Reparto activado: $SMALL para el equipo, $BIG para programar."
fi
sh "$HERE/scripts/install-files.sh" /
systemctl daemon-reload
systemctl restart nodiss-llm
echo "Servicio reiniciado. Comprueba con: nodiss status"
