#!/bin/sh
# Compila llama.cpp con CUDA (más rápido que Vulkan en NVIDIA) y lo instala en
# /opt/nodiss/llama. Requiere el driver de NVIDIA y el toolkit de CUDA instalados.
set -eu
DEST=${NODISS_LLAMA_DIR:-/opt/nodiss/llama}
command -v nvcc >/dev/null || { echo "falta el toolkit de CUDA (nvcc)" >&2; exit 1; }
sudo apt-get install -y git cmake build-essential libcurl4-openssl-dev
WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT
git clone --depth 1 https://github.com/ggml-org/llama.cpp "$WORK/llama.cpp"
cmake -S "$WORK/llama.cpp" -B "$WORK/build" -DGGML_CUDA=ON -DCMAKE_BUILD_TYPE=Release
cmake --build "$WORK/build" --config Release -j"$(nproc)" --target llama-server
sudo rm -rf "$DEST" && sudo mkdir -p "$DEST"
sudo cp -a "$WORK/build/bin"/. "$DEST"/
echo "cuda $(git -C "$WORK/llama.cpp" rev-parse --short HEAD)" | sudo tee "$DEST/VERSION" >/dev/null
sudo systemctl restart nodiss-llm.service || true
echo "Listo: llama.cpp con CUDA en $DEST"
