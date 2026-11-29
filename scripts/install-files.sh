#!/bin/sh
# Copia los archivos de NoDiss a un árbol de destino (DESTDIR).
# Lo usan scripts/install.sh (DESTDIR=/) y iso/build.sh (includes.chroot).
set -eu
SRC=$(cd "$(dirname "$0")/.." && pwd)
DEST=${1:?uso: install-files.sh DESTDIR}
DEST=${DEST%/}

i() { install -D -m "$1" "$2" "$DEST$3"; }

rm -rf "$DEST/usr/lib/nodiss/nodiss"
mkdir -p "$DEST/usr/lib/nodiss/nodiss"
for f in "$SRC"/src/nodiss/*.py; do i 644 "$f" "/usr/lib/nodiss/nodiss/$(basename "$f")"; done
i 755 "$SRC/system/nodiss"             /usr/bin/nodiss
i 755 "$SRC/system/nodiss-root"        /usr/lib/nodiss/nodiss-root
i 755 "$SRC/system/nodiss-llm-start"   /usr/lib/nodiss/nodiss-llm-start
i 755 "$SRC/scripts/fetch-llama.sh"  /usr/lib/nodiss/fetch-llama.sh
i 755 "$SRC/scripts/nvidia-setup.sh" /usr/bin/nodiss-nvidia-setup
i 755 "$SRC/scripts/protect-disk.sh" /usr/bin/nodiss-protect-disk
i 755 "$SRC/scripts/voz-setup.sh"    /usr/bin/nodiss-voz-setup
i 755 "$SRC/scripts/busqueda-setup.sh" /usr/bin/nodiss-busqueda-setup
i 644 "$SRC/system/nodiss-llm.service"        /usr/lib/systemd/system/nodiss-llm.service
i 644 "$SRC/system/nodiss-autopilot.service"  /usr/lib/systemd/user/nodiss-autopilot.service
i 644 "$SRC/system/nodiss-autopilot.timer"    /usr/lib/systemd/user/nodiss-autopilot.timer
i 644 "$SRC/system/org.nodiss.root.policy"    /usr/share/polkit-1/actions/org.nodiss.root.policy
i 644 "$SRC/system/49-nodiss-autopilot.rules" /usr/share/nodiss/49-nodiss-autopilot.rules
i 644 "$SRC/system/org.nodiss.bar.desktop"    /usr/share/applications/org.nodiss.bar.desktop
i 644 "$SRC/system/org.nodiss.bar-autostart.desktop" /etc/xdg/autostart/org.nodiss.bar.desktop
i 644 "$SRC/system/nodiss.svg"                /usr/share/icons/hicolor/scalable/apps/nodiss.svg
i 644 "$SRC/system/kglobalshortcutsrc"      /etc/xdg/kglobalshortcutsrc
i 644 "$SRC/system/kdeglobals"              /etc/xdg/kdeglobals
i 644 "$SRC/system/kded5rc"                 /etc/xdg/kded5rc
# No pisar la configuración que ya exista en el equipo
[ -e "$DEST/etc/nodiss/nodiss.toml" ]   || i 644 "$SRC/system/nodiss.toml"   /etc/nodiss/nodiss.toml
[ -e "$DEST/etc/nodiss/policy.toml" ] || i 644 "$SRC/system/policy.toml" /etc/nodiss/policy.toml
[ -e "$DEST/etc/nodiss/models.ini" ] || i 644 "$SRC/system/models.ini" /etc/nodiss/models.ini
LAF=/usr/share/plasma/look-and-feel/org.nodiss.desktop
i 644 "$SRC/desktop/look-and-feel/org.nodiss.desktop/metadata.json" "$LAF/metadata.json"
i 644 "$SRC/desktop/look-and-feel/org.nodiss.desktop/contents/defaults" "$LAF/contents/defaults"
i 644 "$SRC/desktop/look-and-feel/org.nodiss.desktop/contents/layouts/org.kde.plasma.desktop-layout.js" \
      "$LAF/contents/layouts/org.kde.plasma.desktop-layout.js"
echo "Archivos de NoDiss copiados en ${DEST:-/}"
