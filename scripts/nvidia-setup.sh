#!/bin/sh
# Instala el controlador de NVIDIA desde el repositorio oficial de NVIDIA para
# Debian 13. Hace falta para las RTX serie 50: el driver 550 que trae Debian 13
# no las reconoce. Usa los módulos de kernel abiertos (nvidia-open).
#
# Los nombres de paquete y la URL del repositorio los define NVIDIA y pueden
# cambiar: si algo falla, compara con
# https://docs.nvidia.com/datacenter/tesla/driver-installation-guide/
set -eu
[ "$(id -u)" = 0 ] || { echo "Ejecuta: sudo nodiss-nvidia-setup" >&2; exit 1; }
lspci | grep -qi nvidia || { echo "No veo ninguna GPU NVIDIA."; exit 0; }
. /etc/os-release
[ "${ID:-}" = debian ] && [ "${VERSION_ID:-}" = 13 ] || {
  echo "Este script es para Debian 13. En Ubuntu usa: sudo ubuntu-drivers install" >&2; exit 1; }
KEYRING=cuda-keyring_1.1-1_all.deb
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
curl -fL -o "$TMP/$KEYRING" \
  "https://developer.download.nvidia.com/compute/cuda/repos/debian13/x86_64/$KEYRING"
dpkg -i "$TMP/$KEYRING"
apt-get update
# El metapaquete mantiene los encabezados al día: sin él, el driver no se
# recompila cuando una actualización trae un kernel nuevo.
apt-get install -y linux-headers-amd64 "linux-headers-$(uname -r)" dkms
apt-get install -y nvidia-open
echo "Controlador instalado. Reinicia y luego ejecuta: sudo nodiss setup"
