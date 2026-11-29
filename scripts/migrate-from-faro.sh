#!/bin/sh
# Pasa un equipo con Faro instalado a NoDiss sin perder modelos ni configuración.
#   sudo sh scripts/migrate-from-faro.sh
# Renombra el usuario y los grupos del servicio (mismos uid/gid: los archivos no
# cambian de dueño), mueve /etc, /var/lib y /opt, quita lo instalado con el
# nombre viejo e instala y arranca NoDiss. Se puede repetir sin daño.
set -eu
[ "$(id -u)" = 0 ] || { echo "ejecuta con sudo" >&2; exit 1; }
SRC=$(cd "$(dirname "$0")/.." && pwd)
U=${SUDO_USER:-}

systemctl disable --now faro-llm.service 2>/dev/null || true

# Usuario y grupos
if getent passwd faro-llm >/dev/null && ! getent passwd nodiss-llm >/dev/null; then
  usermod -l nodiss-llm -d /var/lib/nodiss faro-llm
  groupmod -n nodiss-llm faro-llm
fi
getent group faro-autopilot >/dev/null && ! getent group nodiss-autopilot >/dev/null && \
  groupmod -n nodiss-autopilot faro-autopilot

# Datos: modelos, llama.cpp, configuración
[ -d /var/lib/faro ] && [ ! -e /var/lib/nodiss ] && mv /var/lib/faro /var/lib/nodiss
[ -d /opt/faro ] && [ ! -e /opt/nodiss ] && mv /opt/faro /opt/nodiss
if [ -d /etc/faro ] && [ ! -e /etc/nodiss ]; then
  mv /etc/faro /etc/nodiss
  for f in /etc/nodiss/faro.toml*; do [ -e "$f" ] && mv "$f" "$(echo "$f" | sed 's/faro\.toml/nodiss.toml/')"; done
  for f in /etc/nodiss/*; do
    sed -i 's/FARO_/NODISS_/g; s#/var/lib/faro#/var/lib/nodiss#g; s#/opt/faro#/opt/nodiss#g' "$f"
  done
fi
if [ -e /etc/polkit-1/rules.d/49-faro-autopilot.rules ]; then
  rm -f /etc/polkit-1/rules.d/49-faro-autopilot.rules
  AUTOPILOT_RULE=1                      # se vuelve a poner con el nombre nuevo
fi

# Lo instalado con el nombre viejo
rm -rf /usr/lib/faro /usr/share/faro /usr/share/plasma/look-and-feel/org.faro.desktop
rm -f /usr/bin/faro /usr/bin/faro-nvidia-setup /usr/bin/faro-protect-disk \
      /usr/lib/systemd/system/faro-llm.service \
      /usr/lib/systemd/user/faro-autopilot.service /usr/lib/systemd/user/faro-autopilot.timer \
      /usr/share/polkit-1/actions/org.faro.root.policy \
      /usr/share/applications/org.faro.bar.desktop /etc/xdg/autostart/org.faro.bar.desktop \
      /usr/share/icons/hicolor/scalable/apps/faro.svg

sh "$SRC/scripts/install-files.sh" /
NODISS_SKIP_LLAMA=1 sh "$SRC/scripts/post-install.sh"
[ "${AUTOPILOT_RULE:-0}" = 1 ] && cp /usr/share/nodiss/49-nodiss-autopilot.rules /etc/polkit-1/rules.d/
systemctl daemon-reload
systemctl enable --now nodiss-llm.service

# Lo de la persona que instala: configuración, historial y atajo de teclado
if [ -n "$U" ] && [ "$U" != root ]; then
  H=$(getent passwd "$U" | cut -d: -f6)
  for d in .config .local/share; do
    [ -d "$H/$d/faro" ] && [ ! -e "$H/$d/nodiss" ] && mv "$H/$d/faro" "$H/$d/nodiss"
  done
  [ -f "$H/.config/kglobalshortcutsrc" ] && sed -i 's/org\.faro\.bar\.desktop/org.nodiss.bar.desktop/g' "$H/.config/kglobalshortcutsrc"
fi
echo "Listo: NoDiss instalado. Comprueba con: nodiss status"
