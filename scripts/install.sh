#!/bin/sh
# Instala NoDiss sobre un Debian 13 / Ubuntu con KDE Plasma ya instalado.
# Es la forma rápida de probarlo (en una máquina virtual o en arranque dual)
# sin generar la ISO.
set -eu
[ "$(id -u)" = 0 ] || { echo "Ejecuta: sudo sh scripts/install.sh" >&2; exit 1; }
HERE=$(cd "$(dirname "$0")" && pwd)
apt-get update
apt-get install -y python3 python3-pyqt6 curl ca-certificates pkexec polkitd libnotify-bin \
  xdg-utils pciutils brightnessctl wireplumber network-manager libvulkan1 mesa-vulkan-drivers \
  libgomp1 libgtk-3-bin bubblewrap
sh "$HERE/install-files.sh" /
sh "$HERE/post-install.sh"
cat <<MSG

NoDiss está instalado. Siguientes pasos:
  1. (RTX serie 50 en Debian)  sudo nodiss-nvidia-setup   y reinicia
  2. sudo nodiss setup           elige y descarga el modelo para tu hardware
  3. nodiss status               comprueba que el modelo responde
  4. Cierra sesión y vuelve a entrar; abre la barra con Meta+Espacio
MSG
