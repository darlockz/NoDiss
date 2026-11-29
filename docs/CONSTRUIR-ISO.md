# Construir la ISO

La imagen se genera con `live-build`, la herramienta con la que Debian hace
sus propias imágenes en vivo. Hace falta Debian 13, root, internet y unos
15 GB libres. Tarda entre 20 y 60 minutos.

## En Debian 13

```sh
sudo apt install live-build
sudo sh iso/build.sh
```

## Desde Windows 11 (Docker Desktop con WSL 2)

```powershell
docker run --rm -it --privileged -v ${PWD}:/nodiss -w /nodiss debian:trixie `
  sh -c "apt-get update && apt-get install -y live-build curl && sh iso/build.sh"
```

`--privileged` es necesario: live-build monta sistemas de archivos y usa
`chroot`. Si el volumen de Windows da errores de permisos, copia el proyecto
dentro del contenedor (`cp -r /nodiss /build && cd /build`) y saca la ISO al final.

## Qué hace

1. `scripts/install-files.sh` copia NoDiss a `iso/config/includes.chroot/`.
2. `lb config` (ver `iso/auto/config`): Debian trixie, amd64, con `non-free-firmware`.
3. `lb build` instala los paquetes de `iso/config/package-lists/nodiss.list.chroot`
   y ejecuta `iso/config/hooks/normal/0600-nodiss.hook.chroot`, que crea el
   usuario `nodiss-llm`, descarga llama.cpp y activa el servicio.

La imagen lleva `whisper-cli` ya compilado (genérico, AVX2; hace falta `cmake` y
`git` en el equipo que construye) y los paquetes de voz y búsqueda, pero no los
modelos: tras instalar, `sudo nodiss-voz-setup` y `sudo nodiss-busqueda-setup`.

## Probarla

```sh
qemu-system-x86_64 -enable-kvm -m 6G -smp 4 -cdrom iso/nodiss-os-amd64.hybrid.iso
```

En una máquina virtual no hay GPU: `nodiss setup` elegirá un modelo pequeño en
CPU. Sirve para comprobar el escritorio, la barra y el instalador. El modelo de
9B hay que probarlo en hardware real.

Para grabarla en un USB desde Windows: Rufus en modo «imagen DD», o balenaEtcher.

## Si falla

- **«Signature … was created after the --not-after date»**: el reloj del equipo va
  atrasado y apt ve la firma del repositorio como hecha en el futuro. Pon el reloj
  en hora (`timedatectl`) o espera a que la hora del equipo supere la de la firma
  (campo `Date` de `InRelease`). Pasó el 15-11: el reloj iba una hora por detrás.
- **Un paquete no existe**: los nombres cambian entre versiones de Debian.
  Quítalo o corrígelo en `nodiss.list.chroot` y repite. El log está en `iso/build.log`.
- **No descarga llama.cpp**: la imagen se genera igual; tras instalar ejecuta
  `sudo /usr/lib/nodiss/fetch-llama.sh`.
- **El escritorio no sale con la barra de NoDiss**: Ajustes del sistema → Tema
  global → NoDiss. Si no aparece, revisa
  `/usr/share/plasma/look-and-feel/org.nodiss.desktop/`.
- **RTX serie 50 sin aceleración en la sesión en vivo**: es esperable; el
  driver se instala después con `sudo nodiss-nvidia-setup`.

## Estado (15-11-2026): construida y probada en una máquina virtual

Construida en este equipo (`~/nodiss-iso/iso/nodiss-os-amd64.hybrid.iso`, 2,4 GB,
unos 25 minutos con la caché de paquetes) y arrancada con QEMU/KVM sin gráfica.

Verificado (captura en `docs/capturas/iso-escritorio.png`):

- El menú de arranque espera 5 s y arranca solo.
- Entra sin contraseña al escritorio de Plasma, en español, con la hora local.
- La barra de NoDiss se inicia con la sesión (icono en la bandeja y en el panel).

Tres fallos que solo se vieron al arrancarla, ya corregidos:

1. El menú de arranque esperaba ENTER para siempre (`0700-arranque.hook.binary`).
2. Faltaban `user-setup` y `sudo`: sin ellos live-config no crea el usuario en vivo.
3. El grupo `nodiss-autopilot` se creaba como grupo normal y ocupaba el GID 1000;
   live-config fallaba con «The GID 1000 is already in use» y no había usuario con
   el que entrar. Ahora es un grupo de sistema (`post-install.sh`, `nodiss-root`).

Sin verificar todavía:

- Meta+Espacio dentro de la máquina virtual (la tecla enviada por QEMU no abrió la
  barra; puede ser del envío de teclas y no del atajo).
- El instalador (Calamares): el icono del escritorio aún dice «Install Debian».
- `nodiss setup` y un modelo en CPU dentro de la máquina virtual.
- Una instalación completa en disco y el arranque en hardware real.

Para depurar el arranque: iniciar con `-kernel`/`-initrd` de `iso/binary/live/`,
`-serial file:serie.log` y los parámetros
`console=ttyS0,115200 systemd.journald.forward_to_console=1 live-config.debug`.

## Estado (15-11-2026, tarde): reconstruida, instalador probado en máquina virtual

- ISO nueva (2,4 GB) con `whisper-cli` genérico y los paquetes de voz y búsqueda.
  En la sesión en vivo: `whisper-cli` arranca, `nodiss dicta`, `nodiss habla` y
  `nodiss documentos` dicen qué modelo falta y cómo instalarlo.
- El icono y el instalador dicen «NoDiss OS» (`docs/capturas/iso-instalador.png`).
  Siguen diciendo Debian: el logotipo y las imágenes del instalador, su pase de
  diapositivas («Welcome to Debian GNU/Linux») y la bienvenida de Plasma.
- Instalador (Calamares) llevado de principio a fin por teclado sobre un disco
  virtual de 40 GB: borrar disco, usuario, instalar. Terminó en 2,5 minutos, sin
  errores en su registro, con las particiones creadas (ext4 + swap).
- **Arranque desde el disco instalado** (sin la ISO): llega a la pantalla de acceso,
  entra con el usuario creado al escritorio de Plasma con la barra de NoDiss en
  marcha (`docs/capturas/iso-instalado.png`). `nodiss-llm` y `sddm` activados, grupo
  `nodiss-autopilot` de sistema, llama.cpp en `/opt/nodiss/llama`, `whisper-cli`
  presente, usuario de la sesión en vivo eliminado, 6,3 GB ocupados. `nodiss status`
  dice que falta el modelo (hay que ejecutar `sudo nodiss setup`, no probado en la VM).
- **Sin verificar**: `sudo nodiss setup` en el sistema instalado; abrir el instalador con el
  icono del escritorio (se lanzó con `sudo -E calamares` desde la consola serie,
  porque `pkexec` no autoriza fuera de la sesión gráfica); Meta+Espacio; hardware real.
- El instalador propone zona horaria y teclado por la IP (salió America/New_York y
  teclado US), no los del arranque en vivo.
- Para repetir la prueba: `~/nodiss-vm/vm.sh disco` (QEMU sin ventana, consola
  serie en `ser.sock`, usuario `user`/`live`), `ser.py`, `keys.sh`, `shot.sh`.
