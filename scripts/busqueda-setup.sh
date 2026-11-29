#!/bin/sh
# Descarga el modelo de la búsqueda en documentos (EmbeddingGemma, ≈330 MB).
#   sudo nodiss-busqueda-setup
# Corre en el procesador con el llama-server de NoDiss; no usa la gráfica.
set -eu
DIR=${NODISS_BUSQUEDA_DIR:-/var/lib/nodiss/busqueda}
F=embeddinggemma-300M-Q8_0.gguf
command -v curl >/dev/null || { echo "Falta curl (sudo apt install curl)" >&2; exit 1; }
if [ ! -s "$DIR/$F" ]; then
    mkdir -p "$DIR"
    curl -fL --progress-bar -o "$DIR/$F.parte" "https://huggingface.co/ggml-org/embeddinggemma-300M-GGUF/resolve/main/$F"
    mv "$DIR/$F.parte" "$DIR/$F"
    chmod 644 "$DIR/$F"
fi
echo "Búsqueda lista: $DIR/$F. Prueba: nodiss documentos indexa"
