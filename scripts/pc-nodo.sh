#!/bin/sh
# Lado del PC para el nodo de memoria (la laptop por cable, ver docs/NODO-MEMORIA.md):
# conexión «nodiss-nodo» con 10.77.0.1 en el puerto Ethernet, sin puerta de enlace (internet
# sigue por donde iba), y sin ahorro de energía (EEE) en ese puerto: con EEE el enlace
# Realtek se cortaba y se renegociaba. Uso: sudo sh scripts/pc-nodo.sh [interfaz]
set -eu
[ "$(id -u)" = 0 ] || { echo "ejecuta con sudo" >&2; exit 1; }
IF=${1:-$(ls /sys/class/net | grep '^en' | head -1)}
nmcli -t -f NAME connection show | grep -qx nodiss-nodo ||
    nmcli connection add type ethernet ifname "$IF" con-name nodiss-nodo ipv4.method manual \
        ipv4.addresses 10.77.0.1/24 ipv4.never-default yes ipv6.method disabled connection.autoconnect yes
cat > /etc/NetworkManager/dispatcher.d/90-nodiss-eee <<'EOF'
#!/bin/sh
# NoDiss: sin EEE en el cable del nodo de memoria (scripts/pc-nodo.sh).
[ "$CONNECTION_ID" = nodiss-nodo ] && [ "$2" = up ] && /usr/sbin/ethtool --set-eee "$1" eee off || true
EOF
chmod 755 /etc/NetworkManager/dispatcher.d/90-nodiss-eee
command -v ethtool >/dev/null || [ -x /usr/sbin/ethtool ] || apt-get install -y ethtool
echo "Listo: nodiss-nodo en $IF (10.77.0.1), sin EEE al conectarse."
