#!/bin/sh
# LoRA entrenado → modelo GGUF Q4_K_M listo para NoDiss.
#   sh train/export.sh ~/nodiss-train/lora-v1 Qwen3.5-4B-NoDiss-v1
# Convierte el adaptador, lo fusiona con la base en f16, cuantiza a Q4_K_M (igual
# que base-Q4_K_M.gguf, para comparar sin mezclar efectos) y lo copia a
# /var/lib/nodiss/models, donde el modo router lo sirve por su nombre.
set -eu
LORA=$1
NAME=$2
T=${NODISS_TRAIN:-$HOME/nodiss-train}
L=$T/llama.cpp
PYTHONPATH=$L/gguf-py "$T/venv/bin/python" "$L/convert_lora_to_gguf.py" "$LORA" --base "$T/Qwen3.5-4B" \
  --outtype f16 --outfile "$T/$NAME-lora.gguf"
nice -n 10 "$L/build-cpu/bin/llama-export-lora" -m "$T/base-f16.gguf" --lora "$T/$NAME-lora.gguf" \
  -o "$T/$NAME-f16.gguf"
nice -n 10 "$L/build-cpu/bin/llama-quantize" "$T/$NAME-f16.gguf" "$T/$NAME-Q4_K_M.gguf" Q4_K_M
rm -f "$T/$NAME-f16.gguf"
${SUDO:-sudo} install -o nodiss-llm -g nodiss-llm -m 644 "$T/$NAME-Q4_K_M.gguf" "/var/lib/nodiss/models/$NAME-Q4_K_M.gguf"
echo "Instalado: /var/lib/nodiss/models/$NAME-Q4_K_M.gguf (reinicia nodiss-llm para que el router lo vea)"
