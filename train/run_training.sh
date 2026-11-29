#!/bin/sh
# Libera la gráfica (para nodiss-llm), ejecuta un comando y SIEMPRE vuelve a
# arrancar el servicio al salir, aunque el comando falle o se interrumpa.
#
#   sh train/run_training.sh ~/nodiss-train/venv/bin/python train/train_lora.py datos.jsonl salida/
set -u
ROOT=/usr/lib/nodiss/nodiss-root
restore() {
  pkexec "$ROOT" systemctl start nodiss-llm >/dev/null 2>&1 || true
  echo "nodiss-llm: $(systemctl is-active nodiss-llm)"
}
trap restore EXIT INT TERM
pkexec "$ROOT" systemctl stop nodiss-llm || { echo "no pude parar nodiss-llm"; exit 1; }
sleep 2
nvidia-smi --query-gpu=memory.used --format=csv,noheader
"$@"
