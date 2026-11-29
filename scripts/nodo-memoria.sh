#!/bin/sh
# Prepara un disco con un Debian 13 mínimo para que otro equipo (la laptop) preste su
# VRAM y su RAM al PC por un cable Ethernet: arranca sin escritorio, se pone en
# 10.77.0.2 y ejecuta ggml-rpc-server de llama.cpp. El PC (10.77.0.1) lo usa como un
# dispositivo más con llama-server --rpc 10.77.0.2:50052.
#
#   sudo sh scripts/nodo-memoria.sh /dev/sdX [carpeta con ggml-rpc-server y sus .so]
#
# BORRA EL DISCO ENTERO. Se niega a tocar el disco donde está montado /.
# El sistema se construye primero en $NODISS_NODO_ROOT (disco del PC) y se copia al final
# de una vez: dpkg escribiendo directamente en un USB lento tardaba ~40 s por paquete.
# Si la construcción ya existe, solo se copia. Arranca en UEFI desde cualquier equipo
# (shim + grub en la ruta extraíble). Entrada: por SSH con la clave del usuario que
# ejecuta sudo; la cuenta no tiene contraseña (consola cerrada).
set -eu
DEV=${1:?uso: sudo sh scripts/nodo-memoria.sh /dev/sdX [carpeta-bin]}
# Compilación propia del nodo: misma versión que el PC, pero sin -march=native (el PC tiene
# AVX-512 y el i5 de la laptop no: «Illegal instruction») y CUDA sm_75.
BIN=${2:-/home/nodiss/nodiss-llama-rpc/build-nodo/bin}
R=${NODISS_NODO_ROOT:-/var/tmp/nodiss-nodo}
USER_PC=${SUDO_USER:-nodiss}
KEY=$(eval echo "~$USER_PC")/.ssh/id_ed25519.pub
MIRROR=http://deb.debian.org/debian
[ "$(id -u)" = 0 ] || { echo "ejecuta con sudo" >&2; exit 1; }
[ -b "$DEV" ] || { echo "$DEV no es un disco" >&2; exit 1; }
[ -x "$BIN/ggml-rpc-server" ] || { echo "falta $BIN/ggml-rpc-server" >&2; exit 1; }
[ -f "$KEY" ] || { echo "falta la clave $KEY" >&2; exit 1; }
ROOTDISK=$(lsblk -no PKNAME "$(findmnt -no SOURCE /)")
[ "${DEV#/dev/}" != "$ROOTDISK" ] || { echo "$DEV es el disco del sistema" >&2; exit 1; }

M=$(mktemp -d)
binds() { for d in dev dev/pts proc sys; do mount --bind "/$d" "$1/$d"; done; }
unbinds() { for d in dev/pts dev proc sys; do umount "$1/$d" 2>/dev/null || true; done; }
cleanup() { unbinds "$R"; unbinds "$M"; umount "$M/boot/efi" "$M" 2>/dev/null || true; }
trap cleanup EXIT

# 1. Construcción en el disco del PC.
if [ ! -f "$R/.nodo-construido" ]; then
    rm -rf "$R" && mkdir -p "$R"
    debootstrap --variant=minbase --components=main,contrib,non-free,non-free-firmware \
        --include=systemd-sysv,udev,kmod,iproute2,iputils-ping,openssh-server,sudo,ca-certificates,curl,gnupg,less,nano,pciutils,usbutils \
        trixie "$R" "$MIRROR"
    echo nodiss-nodo > "$R/etc/hostname"
    printf '127.0.0.1 localhost\n127.0.1.1 nodiss-nodo\n10.77.0.1 nodiss-pc\n' > "$R/etc/hosts"
    # Red: el cable con IP fija (sin router) y, si lo hay, DHCP en la misma interfaz.
    mkdir -p "$R/etc/systemd/network" "$R/etc/systemd/logind.conf.d"
    printf '[Match]\nName=en*\n\n[Network]\nAddress=10.77.0.2/24\nDHCP=ipv4\nLinkLocalAddressing=no\n' \
        > "$R/etc/systemd/network/10-cable.network"
    # Tapa cerrada: sigue trabajando.
    printf '[Login]\nHandleLidSwitch=ignore\nHandleLidSwitchExternalPower=ignore\nHandleLidSwitchDocked=ignore\n' \
        > "$R/etc/systemd/logind.conf.d/tapa.conf"
    cat > "$R/etc/systemd/system/nodiss-rpc.service" <<'EOF'
[Unit]
Description=NoDiss: presta la VRAM y la RAM de este equipo al PC (llama.cpp rpc-server)
Wants=network-online.target
After=network-online.target

[Service]
User=nodiss
Environment=LD_LIBRARY_PATH=/opt/nodiss/llama
# Presta la gráfica y la RAM (el CPU calcula lo que se le ponga en RAM; 4 hilos = núcleos del i5).
ExecStart=/opt/nodiss/llama/ggml-rpc-server -d CUDA0,CPU -t 4 --host 10.77.0.2 --port 50052
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
    # Sin ahorro de energía en el cable: con EEE el enlace Realtek se cortaba a ratos.
    cat > "$R/etc/systemd/system/nodiss-eee.service" <<'EOF'
[Unit]
Description=NoDiss: sin ahorro de energía en el cable (EEE cortaba el enlace)
After=network-pre.target
[Service]
Type=oneshot
ExecStart=/bin/sh -c "for i in /sys/class/net/en*; do /usr/sbin/ethtool --set-eee $${i##*/} eee off || true; done"
[Install]
WantedBy=multi-user.target
EOF
    binds "$R"
    cp /etc/resolv.conf "$R/etc/resolv.conf"
    chroot "$R" /bin/sh -eu <<'EOF'
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
# shim firmado: arranca aunque Secure Boot esté activo (el driver de NVIDIA, en cambio, necesita
# Secure Boot apagado: su módulo no va firmado). Herramientas para ver la gráfica, la temperatura y la red.
apt-get install -yq linux-image-amd64 linux-headers-amd64 grub-efi-amd64 grub-efi-amd64-signed shim-signed \
    dkms intel-microcode firmware-realtek firmware-misc-nonfree firmware-intel-graphics systemd-resolved \
    htop nvtop lm-sensors ethtool netcat-openbsd util-linux-extra
# Driver del repositorio de NVIDIA (el 550 de Debian no sirve con CUDA 13).
curl -fsSL -o /tmp/k.deb https://developer.download.nvidia.com/compute/cuda/repos/debian13/x86_64/cuda-keyring_1.1-1_all.deb
dpkg -i /tmp/k.deb && rm /tmp/k.deb
apt-get update -q
apt-get install -yq --no-install-recommends nvidia-driver-cuda nvidia-kernel-open-dkms
for k in /lib/modules/*; do dkms autoinstall -k "${k##*/}"; done
update-initramfs -u -k all        # con nouveau bloqueado también al arrancar
useradd -m -s /bin/bash -G sudo,video,render nodiss
passwd -l nodiss >/dev/null
echo 'nodiss ALL=(ALL) NOPASSWD:ALL' > /etc/sudoers.d/nodiss
printf 'PasswordAuthentication no\nPermitRootLogin no\n' > /etc/ssh/sshd_config.d/nodiss.conf
systemctl enable systemd-networkd systemd-resolved ssh nodiss-rpc nodiss-eee
# Sin internet, apt-daily se queda colgado en segundo plano.
systemctl disable apt-daily.timer apt-daily-upgrade.timer
sed -i 's/^GRUB_TIMEOUT=.*/GRUB_TIMEOUT=1/' /etc/default/grub
apt-get clean
EOF
    unbinds "$R"
    touch "$R/.nodo-construido"
fi
# Lo que cambia sin reconstruir: llama.cpp (misma compilación que el PC: el protocolo RPC
# exige versiones iguales; cudart y cublas van junto al binario) y la clave SSH.
rm -rf "$R/opt/nodiss/llama" && mkdir -p "$R/opt/nodiss/llama"
cp -a "$BIN"/ggml-rpc-server "$BIN"/libggml*.so* "$R/opt/nodiss/llama/"
LD_LIBRARY_PATH="$BIN" ldd "$BIN/ggml-rpc-server" "$BIN"/libggml-cuda.so | awk '/libcu(dart|blas)/ {print $3}' | sort -u |
    xargs -r cp -L -t "$R/opt/nodiss/llama/"
install -d -m 700 "$R/home/nodiss/.ssh"
install -m 600 "$KEY" "$R/home/nodiss/.ssh/authorized_keys"
chroot "$R" chown -R nodiss:nodiss /home/nodiss/.ssh

# 2. El disco: particiones, copia de una vez y arranque.
for p in $(lsblk -lno PATH "$DEV" | tail -n +2); do umount "$p" 2>/dev/null || true; done
wipefs -aq "$DEV"
printf 'label: gpt\n,512M,U\n,,L\n' | sfdisk -q "$DEV"
udevadm settle
P1=$(lsblk -lno PATH "$DEV" | sed -n 2p); P2=$(lsblk -lno PATH "$DEV" | sed -n 3p)
mkfs.vfat -F32 -n NODO-EFI "$P1" >/dev/null
mkfs.ext4 -qF -L nodo "$P2"
mount -o noatime "$P2" "$M"
cp -a "$R"/. "$M"/
rm -f "$M/.nodo-construido"
mkdir -p "$M/boot/efi" && mount "$P1" "$M/boot/efi"
cat > "$M/etc/fstab" <<EOF
UUID=$(blkid -s UUID -o value "$P2") / ext4 errors=remount-ro,noatime 0 1
UUID=$(blkid -s UUID -o value "$P1") /boot/efi vfat umask=0077 0 2
EOF
binds "$M"
chroot "$M" /bin/sh -eu <<'EOF'
grub-install --target=x86_64-efi --efi-directory=/boot/efi --removable --no-nvram
update-grub
EOF
unbinds "$M"
ln -sf /run/systemd/resolve/stub-resolv.conf "$M/etc/resolv.conf"
echo "Copiado; vaciando la caché al disco (puede tardar)…"
sync
echo "Listo. Pon el disco en la laptop, únela al PC con el cable y arráncala (UEFI)."
echo "Desde el PC: ssh nodiss@10.77.0.2   ·   prueba: nc -z 10.77.0.2 50052"
