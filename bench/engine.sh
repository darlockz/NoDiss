#!/bin/sh
# Arranca llama-server con una variante de ajustes, mide velocidad y VRAM, y lo apaga.
# Requiere que nodiss-llm esté parado (la GPU libre). No toca el servicio.
#
#   sh bench/engine.sh NOMBRE MODELO.gguf [opciones extra de llama-server...]
#   KEEP=1 sh bench/engine.sh ...      deja el servidor en marcha (PID en /tmp/nodiss-engine.pid)
set -eu
NAME=$1; MODEL=$2; shift 2
DIR=/opt/nodiss/llama
PORT=${PORT:-8644}
HERE=$(cd "$(dirname "$0")" && pwd)
LOG=${TMPDIR:-/tmp}/nodiss-engine-$NAME.log
LD_LIBRARY_PATH=$DIR "$DIR/llama-server" -m "$MODEL" -c "${CTX:-32768}" -ngl 99 \
  --host 127.0.0.1 --port "$PORT" --alias nodiss --jinja --parallel 1 --flash-attn on \
  --chat-template-kwargs '{"enable_thinking":false}' --cache-ram 1024 --no-webui "$@" >"$LOG" 2>&1 &
PID=$!
echo "$PID" > /tmp/nodiss-engine.pid
i=0
until curl -sf "http://127.0.0.1:$PORT/health" >/dev/null 2>&1; do
  i=$((i + 1))
  if ! kill -0 "$PID" 2>/dev/null || [ "$i" -gt 90 ]; then
    echo "$NAME: no arrancó"; tail -5 "$LOG"; exit 1
  fi
  sleep 1
done
VRAM=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits)
printf '%-28s VRAM %5s MiB · ' "$NAME" "$VRAM"
python3 "$HERE/speed.py" "http://127.0.0.1:$PORT"
if [ "${KEEP:-0}" != 1 ]; then
  kill "$PID"; wait "$PID" 2>/dev/null || true
  rm -f /tmp/nodiss-engine.pid
fi
