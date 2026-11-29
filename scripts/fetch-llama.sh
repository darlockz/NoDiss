#!/bin/sh
# Descarga el binario oficial de llama.cpp para Linux y lo deja en /opt/nodiss/llama.
# Por defecto usa la compilación Vulkan: una sola sirve para NVIDIA, AMD e Intel.
# Para exprimir una NVIDIA, compila con CUDA: scripts/build-llama-cuda.sh
#
# En vez de adivinar el nombre del archivo, recorre las descargas de las
# últimas versiones y elige la más nueva que encaja. Si aun así falla:
#   NODISS_LLAMA_URL=https://.../archivo.tar.gz sudo -E /usr/lib/nodiss/fetch-llama.sh
set -eu
BACKEND=${NODISS_LLAMA_BACKEND:-vulkan}        # vulkan | cpu
DEST=${NODISS_LLAMA_DIR:-/opt/nodiss/llama}
# Lista de versiones (de la más nueva a la más vieja). No usamos /latest:
# a veces apunta a una versión sin binarios (solo nightly-tag.txt).
API="https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=30"

URL=${NODISS_LLAMA_URL:-}
if [ -z "$URL" ]; then
  ASSETS=$(curl -fsSL "$API" | grep -o '"browser_download_url": *"[^"]*"' | cut -d'"' -f4 || true)
  [ -n "$ASSETS" ] || { echo "no pude leer la lista de descargas de llama.cpp" >&2; exit 1; }
  LINUX=$(printf '%s\n' "$ASSETS" | grep -iE '(ubuntu|linux)' | grep -iE '(x64|x86_64|amd64)' \
          | grep -iE '\.(tar\.gz|tgz|zip|tar\.xz)$' | grep -viE '(arm|cuda|rocm|hip|sycl|openvino|musa|s390)' || true)
  case "$BACKEND" in
    vulkan) URL=$(printf '%s\n' "$LINUX" | grep -i vulkan | head -1 || true) ;;
    cpu)    URL=$(printf '%s\n' "$LINUX" | grep -viE 'vulkan' | head -1 || true) ;;
    *) echo "backend desconocido: $BACKEND" >&2; exit 2 ;;
  esac
  if [ -z "$URL" ]; then
    echo "no encontré una descarga de Linux x64 ($BACKEND). Algunas disponibles:" >&2
    printf '%s\n' "$ASSETS" | sed 's|.*/||' | head -40 >&2
    exit 1
  fi
fi

TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
NAME=${URL##*/}
echo "Descargando $NAME"
curl -fL --retry 3 -o "$TMP/$NAME" "$URL"
mkdir "$TMP/x"
case "$NAME" in
  *.zip)    command -v unzip >/dev/null || apt-get install -y unzip; unzip -q "$TMP/$NAME" -d "$TMP/x" ;;
  *.tar.xz) tar -xJf "$TMP/$NAME" -C "$TMP/x" ;;
  *)        tar -xzf "$TMP/$NAME" -C "$TMP/x" ;;
esac
SERVER=$(find "$TMP/x" -type f -name llama-server | head -1)
[ -n "$SERVER" ] || { echo "el paquete no trae llama-server" >&2; exit 1; }
rm -rf "$DEST" && mkdir -p "$DEST"
cp -a "$(dirname "$SERVER")"/. "$DEST"/
# Algunas versiones ponen las bibliotecas en ../lib
LIBDIR="$(dirname "$(dirname "$SERVER")")/lib"
[ -d "$LIBDIR" ] && cp -a "$LIBDIR"/. "$DEST"/
chmod +x "$DEST/llama-server"
echo "$NAME $BACKEND" > "$DEST/VERSION"
if "$DEST/llama-server" --version >/dev/null 2>&1 || LD_LIBRARY_PATH="$DEST" "$DEST/llama-server" --version >/dev/null 2>&1; then
  echo "llama.cpp instalado en $DEST ($NAME)"
else
  echo "AVISO: llama-server se copió pero no arranca; prueba: LD_LIBRARY_PATH=$DEST $DEST/llama-server --version" >&2
fi
