#!/bin/sh
# Deja un disco en solo lectura para todo el sistema Linux y lo oculta del
# gestor de archivos. Pensado para proteger el disco de Windows.
#   sudo nodiss-protect-disk sda          proteger
#   sudo nodiss-protect-disk --remove     quitar la protección
set -eu
[ "$(id -u)" = 0 ] || { echo "Ejecuta: sudo nodiss-protect-disk DISCO" >&2; exit 1; }
RULE=/etc/udev/rules.d/99-nodiss-protect-disk.rules
if [ "${1:-}" = "--remove" ]; then
  rm -f "$RULE"; udevadm control --reload
  echo "Protección quitada. Reinicia para que el disco vuelva a ser escribible."; exit 0
fi
DISK=${1:?uso: nodiss-protect-disk DISCO   (p. ej. sda; míralo con: lsblk -d -o NAME,SIZE,MODEL)}
DISK=${DISK#/dev/}
[ -b "/dev/$DISK" ] || { echo "no existe /dev/$DISK" >&2; exit 1; }
[ "$(lsblk -dno TYPE "/dev/$DISK")" = disk ] || { echo "/dev/$DISK no es un disco entero" >&2; exit 1; }
if lsblk -nro MOUNTPOINT "/dev/$DISK" | grep -qxE '/|/boot|/boot/efi|/home|\[SWAP\]'; then
  echo "/dev/$DISK contiene este sistema Linux: no se puede proteger." >&2; exit 1
fi
SERIAL=$(udevadm info -q property -n "/dev/$DISK" | sed -n 's/^ID_SERIAL_SHORT=//p')
MODEL=$(lsblk -dno MODEL "/dev/$DISK")
[ -n "$SERIAL" ] || { echo "no pude leer el número de serie de /dev/$DISK" >&2; exit 1; }
# Por número de serie: sigue valiendo aunque el disco cambie de nombre (sda/sdb).
cat > "$RULE" <<RULES
# NoDiss: disco protegido ($MODEL). Solo lectura y oculto para el escritorio.
ACTION=="add|change", SUBSYSTEM=="block", ENV{ID_SERIAL_SHORT}=="$SERIAL", ENV{UDISKS_IGNORE}="1", RUN+="/usr/sbin/blockdev --setro /dev/%k"
RULES
udevadm control --reload
for dev in $(lsblk -nro NAME "/dev/$DISK"); do
  mp=$(lsblk -nro MOUNTPOINT "/dev/$dev" | head -1)
  [ -n "$mp" ] && umount "/dev/$dev" 2>/dev/null || true
  blockdev --setro "/dev/$dev"
done
echo "Protegido: /dev/$DISK ($MODEL, serie $SERIAL)"
lsblk -o NAME,SIZE,RO,MODEL "/dev/$DISK"
