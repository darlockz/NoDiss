#!/bin/sh
# Pasos que necesitan ejecutarse dentro del sistema de destino (como root).
set -eu
getent passwd nodiss-llm >/dev/null || \
  adduser --system --group --home /var/lib/nodiss --no-create-home nodiss-llm
for g in video render; do getent group "$g" >/dev/null && adduser nodiss-llm "$g" >/dev/null || true; done
# De sistema: como grupo normal ocupaba el GID 1000 y en la ISO impedía crear el usuario
# en vivo («The GID 1000 is already in use»).
groupadd -f --system nodiss-autopilot
# NoDiss lee el registro del sistema (service logs, piloto automático); sin este
# grupo solo ve los mensajes del propio usuario. Aplica a quien instala con sudo.
if [ -n "${SUDO_USER:-}" ] && [ "$SUDO_USER" != root ] && getent group systemd-journal >/dev/null; then
  adduser "$SUDO_USER" systemd-journal >/dev/null || true
fi
install -d -o nodiss-llm -g nodiss-llm /var/lib/nodiss /var/lib/nodiss/models
python3 -m compileall -q /usr/lib/nodiss/nodiss || true
if [ "${NODISS_SKIP_LLAMA:-0}" != 1 ]; then
  /usr/lib/nodiss/fetch-llama.sh || echo "AVISO: no pude descargar llama.cpp; ejecútalo luego: sudo /usr/lib/nodiss/fetch-llama.sh" >&2
fi
systemctl enable nodiss-llm.service 2>/dev/null || true
command -v gtk-update-icon-cache >/dev/null && gtk-update-icon-cache -q /usr/share/icons/hicolor || true
