#!/bin/sh
# Genera nodiss-os-amd64.hybrid.iso. Ejecutar como root en Debian 13 (o en un
# contenedor, ver docs/CONSTRUIR-ISO.md). Necesita internet y ~15 GB libres.
set -eu
[ "$(id -u)" = 0 ] || { echo "Ejecuta como root: sudo sh iso/build.sh" >&2; exit 1; }
HERE=$(cd "$(dirname "$0")" && pwd)
command -v lb >/dev/null || apt-get install -y live-build
cd "$HERE"
chmod +x auto/* config/hooks/normal/*.hook.*
# Se conserva la caché de paquetes entre construcciones (NODISS_ISO_PURGE=1 la borra).
if [ "${NODISS_ISO_PURGE:-0}" = 1 ]; then lb clean --purge 2>/dev/null || true; else lb clean 2>/dev/null || true; fi
rm -rf config/includes.chroot config/includes.binary
sh ../scripts/install-files.sh "$HERE/config/includes.chroot"
install -D -m 755 ../scripts/post-install.sh config/includes.chroot/usr/share/nodiss/post-install.sh
# Marca propia del instalador (Calamares) y del menú de arranque, en vez de la de Debian.
B=config/includes.chroot/etc/calamares/branding/nodiss
mkdir -p "$B" config/includes.binary/isolinux config/includes.binary/boot/grub
cp branding/nodiss/branding.desc branding/nodiss/show.qml branding/nodiss/logo.png \
   branding/nodiss/welcome.png branding/nodiss/slide1.png "$B"/
for d in isolinux boot/grub; do cp branding/nodiss/splash.png config/includes.binary/$d/splash.png; done
# Dictado: whisper-cli compilado aquí, genérico (AVX2), para que la imagen no necesite
# compilador. Los modelos de voz y de búsqueda no van en la imagen: se bajan después con
# «sudo nodiss-voz-setup» y «sudo nodiss-busqueda-setup», como el modelo con «nodiss setup».
if command -v cmake >/dev/null && command -v git >/dev/null; then
    NODISS_WHISPER_DIR="$HERE/config/includes.chroot/usr/lib/nodiss/whisper" \
        NODISS_WHISPER_GENERICO=1 NODISS_SOLO_BINARIO=1 sh ../scripts/voz-setup.sh
else
    echo "Sin cmake o git: la imagen irá sin whisper-cli (nodiss-voz-setup lo compilará)" >&2
fi
lb config
lb build
ls -lh "$HERE"/*.iso
