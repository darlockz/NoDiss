#!/bin/sh
# LoRA v2 de principio a fin, sin nadie delante. Cada fase se salta si ya está hecha.
#   sh train/v2.sh [gen|trazas|datos|entrenar]     (sin argumento: todas)
# 1. gen:      el 9B inventa tareas comprobadas       → ~/nodiss-train/v2/tareas.jsonl
# 2. trazas:   NoDiss las resuelve (2 pasadas); se guardan los aciertos → trazas.jsonl
# 3. datos:    trazas + una conversación por tarea del banco (no tres: el v1 memorizó)
# 4. entrenar: para nodiss-llm, entrena y lo vuelve a arrancar (train/run_training.sh)
# La exportación (train/export.sh) y la medida con --level reserva van aparte: instalar
# el modelo necesita root.
set -eu
cd "$(dirname "$0")/.."
V=$HOME/nodiss-train/v2
mkdir -p "$V"
FASE=${1:-todas}
export PYTHONPATH=src

if [ "$FASE" = todas ] || [ "$FASE" = gen ]; then
  python3 train/gen_tasks.py "$V/tareas.jsonl" --n "${N_GEN:-700}" >> "$V/gen.log" 2>&1
fi
if [ "$FASE" = todas ] || [ "$FASE" = trazas ]; then
  python3 bench/run.py --tasks-file "$V/tareas.jsonl" --reps 2 --save-traces "$V/trazas.jsonl" \
    --out "$V/trazas-banco" > "$V/trazas.log" 2>&1
fi
if [ "$FASE" = todas ] || [ "$FASE" = datos ]; then
  python3 - "$V" <<'PY'
import json, sys, os
V = sys.argv[1]
out, seen = [], set()
for line in open(os.path.expanduser("~/nodiss-train/datos/banco-3x.jsonl")):
    r = json.loads(line)
    if r["task"] not in seen:                 # una por tarea del banco
        seen.add(r["task"]); out.append(line)
n_banco = len(out)
out += [l for l in open(f"{V}/trazas.jsonl") if l.strip()]
open(f"{V}/datos-v2.jsonl", "w").writelines(out)
print(f"datos-v2: {n_banco} del banco + {len(out) - n_banco} generadas = {len(out)}")
PY
fi
if [ "$FASE" = todas ] || [ "$FASE" = entrenar ]; then
  sh train/run_training.sh "$HOME/nodiss-train/venv/bin/python" train/train_lora.py \
    "$V/datos-v2.jsonl" "$HOME/nodiss-train/lora-v2" --epochs "${EPOCHS:-2}" > "$V/train.log" 2>&1
fi
echo "v2: fase $FASE terminada"
