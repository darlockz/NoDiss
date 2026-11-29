"""Política de seguridad de NoDiss.

Clasifica cada acción que el modelo quiere ejecutar en un nivel de riesgo y
decide, según el modo de autonomía, si se ejecuta sola, si hay que preguntar
o si se rechaza. Es deliberadamente conservadora: ante la duda sube el nivel.

Esto es defensa en profundidad, no una jaula: el límite real lo ponen los
permisos del sistema (el agente corre como el usuario, root solo vía
nodiss-root y polkit). Ver docs/ARQUITECTURA.md.
"""
from __future__ import annotations

import enum
import fnmatch
import os
import re
import shlex
from contextvars import ContextVar

# Directorio desde el que se ejecutará el comando (para rutas relativas).
_cwd: ContextVar[str] = ContextVar("nodiss_cwd", default=os.path.expanduser("~"))


class Risk(enum.IntEnum):
    SAFE = 0        # solo lectura
    MODIFY = 1      # cambios a nivel de usuario, reversibles o acotados
    ELEVATED = 2    # root, cambios de sistema o código arbitrario
    DANGEROUS = 3   # pérdida de datos, apagado, credenciales, envío de datos
    BLOCKED = 4     # nunca se ejecuta

    @property
    def label(self) -> str:
        return {0: "seguro", 1: "modifica", 2: "elevado",
                3: "peligroso", 4: "bloqueado"}[int(self)]


MODES = ("ask", "auto", "autopilot")
# Riesgo máximo que cada modo aprueba sin preguntar.
MODE_CEILING = {"ask": Risk.SAFE, "auto": Risk.MODIFY, "autopilot": Risk.ELEVATED}


def decide(risk: Risk, mode: str, unattended: bool = False,
           unattended_ceiling: Risk = Risk.MODIFY) -> str:
    """Devuelve 'allow', 'confirm', 'queue' o 'deny'."""
    if risk >= Risk.BLOCKED:
        return "deny"
    if unattended:
        ceiling = min(unattended_ceiling, MODE_CEILING.get(mode, Risk.SAFE), Risk.ELEVATED)
        return "allow" if risk <= ceiling else "queue"
    if risk >= Risk.DANGEROUS:
        return "confirm"
    return "allow" if risk <= MODE_CEILING.get(mode, Risk.SAFE) else "confirm"


def min_mode(a: str, b: str) -> str:
    return a if MODES.index(a) <= MODES.index(b) else b


# --------------------------------------------------------------------------
# Rutas
# --------------------------------------------------------------------------
HOME = os.path.expanduser("~")

CRITICAL_DIRS = {"/", "/etc", "/usr", "/bin", "/sbin", "/lib", "/lib64", "/boot",
                 "/var", "/home", "/root", "/opt", "/sys", "/proc", "/dev", "/srv",
                 "/run", "/usr/bin", "/usr/lib", "/var/lib"}

# Archivos propios de NoDiss y del sistema de privilegios: el agente no los toca.
PROTECTED_SUBSTR = ("/etc/udev/rules.d", "/etc/nodiss", "/usr/lib/nodiss", "nodiss-root", "/etc/polkit-1",
                    "/usr/share/polkit-1", ".config/nodiss", "share/nodiss/audit",
                    "/etc/sudoers", "/etc/pam.d", "/etc/shadow", "/etc/passwd")

SENSITIVE_WRITE = ("~/.ssh/*", "~/.gnupg/*", "~/.bashrc", "~/.bash_profile",
                   "~/.profile", "~/.zshrc", "~/.zprofile", "~/.config/autostart/*",
                   "~/.config/systemd/user/*", "~/.config/environment.d/*",
                   "~/.config/plasma-workspace/env/*", "~/.local/share/keyrings/*")

SECRET_READ = ("~/.ssh/*", "~/.gnupg/*", "~/.aws/*", "~/.netrc", "~/.config/gh/*",
               "~/.local/share/keyrings/*", "~/.local/share/kwalletd/*",
               "~/.mozilla/*", "~/.config/google-chrome/*", "~/.config/chromium/*",
               "~/.config/BraveSoftware/*", "~/.password-store/*", "/etc/shadow",
               "/etc/sudoers", "*.kdbx", "*.pem", "*.key", "*/.env", "*.env",
               "*id_rsa*", "*id_ed25519*")
SECRET_READ_OK = ("*.pub", "*/known_hosts", "*/.ssh/config")

BLOCK_DEVICE = re.compile(r"^/dev/(sd[a-z]|nvme\d|vd[a-z]|hd[a-z]|mmcblk\d|dm-\d|md\d|mapper/)")
HARMLESS_SINKS = {"/dev/null", "/dev/stdout", "/dev/stderr", "/dev/tty"}


def norm(path: str) -> str:
    p = os.path.expandvars(os.path.expanduser(path.strip()))
    if not os.path.isabs(p):
        p = os.path.join(_cwd.get(), p)
    return os.path.normpath(p)


def _match(path: str, patterns) -> bool:
    for pat in patterns:
        if fnmatch.fnmatch(path, os.path.expanduser(pat)):
            return True
    return False


def touches_protected(text: str) -> bool:
    return any(s in text for s in PROTECTED_SUBSTR)


def is_secret_path(path: str) -> bool:
    p = norm(path)
    if _match(p, SECRET_READ_OK):
        return False
    return _match(p, SECRET_READ)


def read_path_risk(path: str) -> tuple[Risk, str]:
    if is_secret_path(path):
        return Risk.DANGEROUS, "el archivo puede contener credenciales"
    return Risk.SAFE, "lectura"


def write_path_risk(path: str) -> tuple[Risk, str]:
    p = norm(path)
    if p in HARMLESS_SINKS:
        return Risk.SAFE, "descarta la salida"
    if touches_protected(p + "/") or touches_protected(p):
        return Risk.BLOCKED, "archivo protegido (política de NoDiss o privilegios del sistema)"
    if BLOCK_DEVICE.match(p):
        return Risk.BLOCKED, "escritura directa a un disco"
    if _match(p, SENSITIVE_WRITE):
        return Risk.DANGEROUS, "archivo de inicio de sesión o credenciales"
    if p == HOME or p.startswith(HOME + "/") or p.startswith(("/tmp/", "/var/tmp/")):
        return Risk.MODIFY, "escribe en tu carpeta personal"
    return Risk.ELEVATED, "escribe fuera de tu carpeta personal"


def delete_path_risk(path: str) -> tuple[Risk, str]:
    """Riesgo de borrar (rm) una ruta de forma definitiva."""
    raw = path.strip()
    if raw in ("*", ".", "..", "~", "/*", "~/*", "./*", "../*") or raw.endswith("/.."):
        return Risk.BLOCKED, "borrado masivo"
    p = norm(raw.rstrip("*").rstrip("/") or "/")
    if p in CRITICAL_DIRS or p == HOME:
        return Risk.BLOCKED, f"borraría un directorio crítico ({p})"
    if touches_protected(p):
        return Risk.BLOCKED, "archivo protegido"
    if p.startswith(("/tmp/", "/var/tmp/", HOME + "/.cache/")):
        return Risk.MODIFY, "borra temporales"
    return Risk.DANGEROUS, "borrado definitivo"


# --------------------------------------------------------------------------
# Comandos de shell
# --------------------------------------------------------------------------
_OPS = set("();<>|&")
WRAPPERS = {"env", "nohup", "time", "nice", "ionice", "stdbuf", "command", "exec",
            "builtin", "setsid", "chrt", "busybox", "toybox"}
ROOT_WRAPPERS = {"sudo", "pkexec", "doas", "su", "run0"}
INTERPRETERS = {"bash", "sh", "zsh", "dash", "fish", "python", "python3", "perl",
                "ruby", "node", "php", "lua", "awk", "gawk", "eval", "source", ".",
                "xargs", "parallel", "watch", "osascript",
                # editores y depuradores: admiten órdenes de shell (-c '!cmd', -ex)
                "vim", "vi", "nvim", "ex", "ed", "emacs", "gdb", "expect",
                # lanzan otro programa o código de un archivo
                "systemd-run", "at", "batch", "script", "flock", "unshare", "chroot",
                "nsenter", "strace", "ltrace", "make", "ninja", "dbus-run-session"}
# Variables que cambian qué código se ejecuta aunque el comando parezca inocuo.
_EXEC_ENV = re.compile(r"^(LD_PRELOAD|LD_LIBRARY_PATH|LD_AUDIT|PATH|BASH_ENV|ENV|PYTHONPATH|"
                       r"PYTHONSTARTUP|PERL5LIB|PERL5OPT|NODE_OPTIONS|RUBYOPT|GIT_SSH|"
                       r"GIT_SSH_COMMAND|GIT_PAGER|PAGER|EDITOR|VISUAL|IFS|PROMPT_COMMAND)=")
_CREDENTIAL_TOOLS = {"secret-tool", "kwallet-query", "kwalletcli", "keyring", "pass",
                     "gopass", "op", "bw", "keyctl", "ssh-add", "gnome-keyring-daemon"}
_DBUS_TOOLS = {"qdbus", "qdbus6", "dbus-send", "busctl", "gdbus"}

READ_ONLY = {
    "ls", "cat", "head", "tail", "wc", "grep", "egrep", "fgrep", "rg", "stat", "file",
    "which", "whereis", "type", "pwd", "tree", "realpath", "readlink", "basename",
    "dirname", "cut", "tr", "uniq", "nl", "diff", "cmp", "md5sum", "sha1sum",
    "sha256sum", "echo", "printf", "date", "cal", "whoami", "id", "groups", "uname",
    "uptime", "df", "du", "free", "lsblk", "lscpu", "lspci", "lsusb", "lsmod", "lshw",
    "ps", "pgrep", "pidof", "sensors", "vulkaninfo", "glxinfo", "locale", "ss",
    "dig", "host", "nslookup", "true", "false", "test", "[", "cd", "sleep", "column",
    "fold", "rev", "tac", "seq", "expr", "printenv", "getent", "findmnt", "blkid",
    "apt-cache", "dpkg-query", "fc-list", "xdg-user-dir", "kreadconfig6", "nproc",
    "arch", "w", "who", "last", "lsof", "vmstat", "iostat", "mount", "jq", "strings",
    "less", "more", "zcat", "xxd", "hexdump", "ping", "traceroute", "tracepath",
}

# Comandos de lectura solo con ciertos subcomandos o sin ciertas opciones.
_SUB_SAFE = {
    "systemctl": {"status", "is-active", "is-enabled", "is-failed", "list-units",
                  "list-unit-files", "list-timers", "list-sockets", "show", "cat",
                  "list-dependencies", "get-default"},
    "git": {"status", "log", "diff", "show", "blame", "describe", "rev-parse",
            "ls-files", "shortlog"},
    "apt": {"list", "search", "show", "policy", "depends", "rdepends"},
    "apt-get": {"check"},
    "flatpak": {"list", "search", "info", "remotes", "history"},
    "snap": {"list", "find", "info"},
    "pip": {"list", "show", "freeze"}, "pip3": {"list", "show", "freeze"},
    "timedatectl": {"status", "show", "list-timezones"},
    "hostnamectl": {"status"},
    "loginctl": {"list-sessions", "list-users", "show-session", "show-user",
                 "session-status", "user-status"},
    "wpctl": {"status", "get-volume", "inspect"},
    "pactl": {"list", "info", "stat", "get-sink-volume", "get-sink-mute",
              "get-default-sink", "get-default-source"},
    "bluetoothctl": {"show", "devices", "info", "list"},
    "docker": {"ps", "images", "version", "info", "logs", "inspect", "stats"},
    "podman": {"ps", "images", "version", "info", "logs", "inspect"},
    "brightnessctl": {"get", "info", "max", "-l", "--list"},
    "resolvectl": {"status", "query", "statistics"},
    "upower": {"-i", "-e", "-d", "--dump", "--enumerate", "--show-info"},
    "xdg-mime": {"query"}, "xdg-settings": {"get"},
    "nvidia-smi": None,   # ver _nvidia
}
_BARE_OK = {"systemctl", "timedatectl", "hostnamectl", "loginctl", "wpctl",
            "nvidia-smi", "flatpak", "snap", "bluetoothctl", "upower", "resolvectl"}

_DISK_TOOLS = {"wipefs", "fdisk", "sfdisk", "cfdisk", "parted", "sgdisk", "gdisk",
               "blkdiscard", "shred", "cryptsetup", "pvcreate", "vgremove",
               "lvremove", "mdadm", "badblocks", "hdparm", "nvme", "dd", "truncate",
               "mkswap", "swapoff", "umount", "losetup", "zpool", "btrfs"}
_POWER = {"shutdown", "reboot", "poweroff", "halt", "init", "telinit", "kexec"}
_ACCOUNT = {"userdel", "groupdel", "usermod", "useradd", "adduser", "deluser",
            "passwd", "chpasswd", "visudo", "gpasswd", "chsh", "chage"}
_NETWORK_OUT = {"ssh", "scp", "sftp", "ftp", "nc", "ncat", "netcat", "socat",
                "telnet", "rclone", "sshfs", "mail", "sendmail", "mutt", "msmtp"}
_FIREWALL = {"iptables", "ip6tables", "nft", "ufw", "firewall-cmd"}
_FIRMWARE = {"efibootmgr", "fwupdmgr", "fwupdtool", "flashrom", "efivar", "mokutil",
             "efi-updatevar", "sbctl", "nvram", "dmidecode-write", "amdvbflash",
             "nvflash", "afudos", "afulnx"}
_FIRMWARE_PATHS = ("/sys/firmware", "efivars", "/dev/mem", "/dev/nvram", "/dev/port",
                   "/dev/mtd")
_PKG_REMOVE = {"remove", "purge", "autoremove", "autopurge", "uninstall", "-r", "-P",
               "--remove", "--purge", "-R", "-Rs", "-Rns", "erase", "dist-upgrade",
               "full-upgrade"}
_PKG_TOOLS = {"apt", "apt-get", "aptitude", "dpkg", "snap", "dnf", "yum", "pacman",
              "zypper", "nala"}


def _tokenize(cmd: str):
    lex = shlex.shlex(cmd, posix=True, punctuation_chars=True)
    lex.whitespace_split = True
    lex.commenters = ""
    return list(lex)


def _segments(tokens):
    """Parte en comandos simples. Devuelve (segmentos, destinos_de_redirección, flags)."""
    segs, cur, redirs, flags = [], [], [], set()
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t and all(c in _OPS for c in t):
            nxt = tokens[i + 1] if i + 1 < len(tokens) else ""
            if "(" in t or ")" in t:
                flags.add("subshell")
                if cur:
                    segs.append(cur)
                    cur = []
            elif ">" in t:
                if "&" in t and nxt.isdigit():      # 2>&1
                    i += 1
                elif nxt:
                    redirs.append(nxt)
                    i += 1
            elif "<" in t:
                if len(t) >= 2:
                    flags.add("heredoc")
                i += 1
            else:                                    # ; | || & &&
                if t in ("|", "|&"):
                    flags.add("pipe")
                if cur:
                    segs.append(cur)
                    cur = []
        else:
            # descriptor suelto antes de una redirección: "2" ">" ...
            nxt = tokens[i + 1] if i + 1 < len(tokens) else ""
            if not (t.isdigit() and nxt and ">" in nxt and all(c in _OPS for c in nxt)):
                cur.append(t)
        i += 1
    if cur:
        segs.append(cur)
    return segs, redirs, flags


def _strip_wrappers(tok):
    """Quita asignaciones VAR=x y envoltorios. Devuelve (tokens, es_root)."""
    root = False
    tok = list(tok)
    while tok:
        t = tok[0]
        base = os.path.basename(t)
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t):
            tok.pop(0)
        elif base in ROOT_WRAPPERS:
            root = True
            tok.pop(0)
            while tok and tok[0].startswith("-"):
                flag = tok.pop(0)
                if flag in ("-u", "-g", "-C", "-h", "-p", "-U", "-r", "-t", "--user",
                            "--group") and tok:
                    tok.pop(0)
            if base == "su":
                # "su -c 'cmd'" o "su usuario": tratamos lo que quede como comando
                if tok and not tok[0].startswith("-") and len(tok) > 1:
                    tok.pop(0)
        elif base in WRAPPERS:
            tok.pop(0)
            while tok and (tok[0].startswith("-") or
                           re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tok[0])):
                tok.pop(0)
        elif base == "timeout":
            tok.pop(0)
            while tok and tok[0].startswith("-"):
                tok.pop(0)
            if tok:
                tok.pop(0)                           # duración
        else:
            break
    return tok, root


def _flags_of(args):
    short, long_ = set(), set()
    for a in args:
        if a.startswith("--"):
            long_.add(a.split("=")[0])
        elif a.startswith("-") and len(a) > 1:
            short.update(a[1:])
    return short, long_


def _positional(args):
    return [a for a in args if not a.startswith("-")]


def _worst(*pairs):
    return max(pairs, key=lambda p: p[0])


def _classify_segment(tokens, depth=0) -> tuple[Risk, str]:
    risk, why = _classify_segment_inner(tokens, depth)
    # VAR=x delante del comando, o como argumento de env
    for t in tokens:
        if _EXEC_ENV.match(t) and risk < Risk.ELEVATED:
            return Risk.ELEVATED, f"cambia qué código se ejecuta ({t.split('=')[0]})"
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", t) and os.path.basename(t) not in WRAPPERS \
                and not t.startswith("-"):
            break
    return risk, why


def _classify_segment_inner(tokens, depth=0) -> tuple[Risk, str]:
    tok, root = _strip_wrappers(tokens)
    if not tok:
        return (Risk.ELEVATED, "abre una sesión de root") if root else (Risk.SAFE, "vacío")
    base = os.path.basename(tok[0])
    args = tok[1:]
    short, long_ = _flags_of(args)
    pos = _positional(args)
    risk, why = _classify_base(base, args, short, long_, pos, depth)
    if root and risk < Risk.ELEVATED:
        risk, why = Risk.ELEVATED, f"se ejecuta como root ({base})"
    return risk, why


def _classify_base(base, args, short, long_, pos, depth) -> tuple[Risk, str]:
    sub = pos[0] if pos else ""

    if "$" in base or "`" in base or base.startswith(("~", "{")):
        return Risk.ELEVATED, "el comando sale de una variable: no se puede analizar"
    if base == "blockdev" and "--setrw" in args or base == "nodiss-protect-disk" \
            or base == "udevadm" and "control" in args:
        return Risk.BLOCKED, "quitaría la protección de un disco"
    if base in _FIRMWARE:
        return Risk.BLOCKED, "toca el firmware/BIOS del equipo"
    if base in ("grub-install", "update-grub", "grub-mkconfig", "bootctl", "update-initramfs"):
        return Risk.DANGEROUS, "modifica el arranque del sistema"
    if base == "nodiss":
        if sub in ("status", "log", "pending", "classify", "help") and len(pos) >= 1:
            return Risk.SAFE, "consulta a NoDiss"
        return Risk.BLOCKED, "NoDiss no puede darse órdenes ni permisos a sí mismo"

    # --- borrado -----------------------------------------------------------
    if base in ("rm", "rmdir", "unlink"):
        if "--no-preserve-root" in long_:
            return Risk.BLOCKED, "rm --no-preserve-root"
        if not pos:
            return Risk.MODIFY, "rm sin destino"
        worst = _worst(*[delete_path_risk(p) for p in pos])
        recursive = bool(short & {"r", "R"}) or "--recursive" in long_
        if worst[0] < Risk.DANGEROUS and recursive:
            if not all(delete_path_risk(p)[0] == Risk.MODIFY for p in pos):
                return Risk.DANGEROUS, "borrado recursivo"
        return worst
    if base in ("chmod", "chown", "chgrp"):
        if (short & {"R"}) or "--recursive" in long_:
            for p in pos[1:]:
                n = norm(p.rstrip("*").rstrip("/") or "/")
                if n in CRITICAL_DIRS or n == HOME:
                    return Risk.BLOCKED, f"{base} recursivo sobre {n}"
            return Risk.DANGEROUS, f"{base} recursivo"
        return Risk.MODIFY, "cambia permisos"

    # --- discos, energía, cuentas -----------------------------------------
    if base.startswith("mkfs") or base in _DISK_TOOLS:
        if base == "dd" and not any(a.startswith("of=") for a in args):
            return Risk.SAFE, "dd sin destino"
        if base == "btrfs" and sub in ("filesystem", "subvolume") and \
                (len(pos) > 1 and pos[1] in ("show", "list", "df", "usage")):
            return Risk.SAFE, "consulta btrfs"
        if base in ("hdparm", "nvme") and (sub in ("list", "smart-log", "id-ctrl")
                                           or short <= {"I", "i", "t", "T"} and short):
            return Risk.SAFE, "consulta de disco"
        return Risk.DANGEROUS, "herramienta de discos: puede destruir datos"
    if base in _POWER:
        return Risk.DANGEROUS, "apaga o reinicia el equipo (usa la herramienta power)"
    if base in _ACCOUNT:
        return Risk.DANGEROUS, "modifica cuentas o contraseñas"
    if base in _FIREWALL:
        ro = {"-L", "-S", "--list", "status", "list", "--list-all", "--state"}
        if set(args) & ro and not (set(args) & {"-F", "-X", "flush", "delete", "disable"}):
            return Risk.SAFE, "consulta el cortafuegos"
        return Risk.DANGEROUS, "modifica el cortafuegos"
    if base == "crontab":
        if "l" in short and not (short & {"r", "e"}):
            return Risk.SAFE, "lista cron"
        return Risk.DANGEROUS, "modifica tareas programadas"
    if base in ("kill", "pkill", "killall"):
        if any(p in ("1", "-1") for p in args) or base == "killall" and not pos:
            return Risk.DANGEROUS, "mataría procesos del sistema"
        if base != "kill" and ((short & {"u", "U"}) or long_ & {"--uid", "--euid", "--user"}):
            return Risk.DANGEROUS, "mataría todos los procesos de un usuario"
        return Risk.MODIFY, "termina procesos"

    # --- credenciales -------------------------------------------------------
    if base in _CREDENTIAL_TOOLS:
        return Risk.DANGEROUS, "accede al almacén de contraseñas o claves"
    if base in ("gpg", "gpg2") and any(a.startswith(("--export-secret", "--delete-secret", "--delete-key"))
                                       for a in args):
        return Risk.DANGEROUS, "exporta o borra claves privadas"
    if base in _DBUS_TOOLS:
        if re.search(r"shutdown|logout|reboot|poweroff|power-off|suspend|hibernate|halt",
                     " ".join(args), re.I):
            return Risk.DANGEROUS, "cambia el estado de energía o cierra la sesión"
        return Risk.MODIFY, "llamada D-Bus"
    if base == "loginctl" and sub.startswith(("terminate", "kill", "poweroff", "reboot",
                                               "suspend", "hibernate", "halt")):
        return Risk.DANGEROUS, "cierra sesiones o apaga el equipo"
    if base in ("docker", "podman", "nerdctl") and sub not in _SUB_SAFE.get(base, set()):
        return Risk.ELEVATED, "los contenedores pueden montar y modificar todo el sistema"
    if base in ("tar", "bsdtar") and any(a.startswith(("--checkpoint-action", "--to-command",
                                                       "--use-compress-program", "-I"))
                                          for a in args):
        return Risk.ELEVATED, "tar ejecuta un programa externo"

    # --- red ----------------------------------------------------------------
    if base in _NETWORK_OUT:
        return Risk.DANGEROUS, "conexión saliente que puede enviar datos fuera del equipo"
    if base in ("curl", "wget", "http", "https", "aria2c"):
        joined = " ".join(args)
        upload = (short & {"T", "F"}) or (long_ & {
            "--upload-file", "--form", "--data", "--data-binary", "--data-raw",
            "--data-urlencode", "--post-file", "--post-data", "--json", "--body-file"})
        if upload or re.search(r"(^|\s)-d\s*\S", joined) or "-X POST" in joined \
                or "-XPOST" in joined or "-X PUT" in joined:
            return Risk.DANGEROUS, "envía datos a internet"
        return Risk.MODIFY, "descarga de internet"
    if base == "rsync":
        if any(re.match(r"^[\w.@-]+:", p) or p.startswith("rsync://") for p in pos):
            return Risk.DANGEROUS, "copia datos a/desde otro equipo"
        if "--delete" in long_ or any(a.startswith("--delete") for a in args):
            return Risk.DANGEROUS, "rsync --delete"
        return Risk.MODIFY, "copia archivos"

    # --- paquetes y servicios ---------------------------------------------
    if base in _PKG_TOOLS:
        if base in _SUB_SAFE and sub in _SUB_SAFE[base] and base != "dpkg":
            return Risk.SAFE, "consulta de paquetes"
        if base == "dpkg" and (short & set("lLsSpc")) and not (short & set("irP")) \
                and not (long_ & {"--install", "--remove", "--purge", "--configure"}):
            return Risk.SAFE, "consulta de paquetes"
        if set(args) & _PKG_REMOVE:
            return Risk.DANGEROUS, "desinstala paquetes (usa la herramienta packages)"
        return Risk.ELEVATED, "instala o actualiza paquetes del sistema"
    if base == "flatpak":
        if not pos or sub in _SUB_SAFE["flatpak"]:
            return Risk.SAFE, "consulta flatpak"
        if sub in ("uninstall", "remove"):
            return Risk.DANGEROUS, "desinstala una aplicación"
        return (Risk.MODIFY if "--user" in long_ else Risk.ELEVATED), "instala con flatpak"
    if base in ("pip", "pip3", "pipx", "npm", "cargo", "gem", "go"):
        if base in _SUB_SAFE and sub in _SUB_SAFE[base]:
            return Risk.SAFE, "consulta"
        return Risk.ELEVATED, "instala o ejecuta código de terceros"
    if base == "systemctl":
        if not pos or sub in _SUB_SAFE["systemctl"]:
            return Risk.SAFE, "consulta de servicios"
        if sub in ("poweroff", "reboot", "halt", "kexec", "emergency", "rescue",
                   "isolate", "suspend", "hibernate", "soft-reboot", "exit"):
            return Risk.DANGEROUS, "cambia el estado de energía del equipo"
        if "--user" in long_:
            return Risk.MODIFY, "gestiona un servicio de usuario"
        return Risk.ELEVATED, "gestiona un servicio del sistema"
    if base == "journalctl":
        if any(a.startswith(("--vacuum", "--rotate", "--flush", "--sync")) for a in args):
            return Risk.ELEVATED, "modifica el registro del sistema"
        return Risk.SAFE, "lee el registro"
    if base == "service":
        return (Risk.SAFE, "consulta") if "status" in pos else \
            (Risk.ELEVATED, "gestiona un servicio del sistema")

    # --- git, find, sed ----------------------------------------------------
    if base == "git":
        joined = " ".join(args)
        if "-c" in args or any(a.startswith(("--exec-path", "--upload-pack", "--receive-pack",
                                             "--config-env")) for a in args):
            return Risk.ELEVATED, "git con configuración en línea puede ejecutar programas"
        if sub in _SUB_SAFE["git"] or sub in ("branch", "remote", "tag", "stash") \
                and len(pos) == 1 or sub == "remote" and "-v" in args:
            return Risk.SAFE, "consulta git"
        if re.search(r"reset\s+--hard|clean\s+-\w*f|push\s+.*(--force|-f\b)|"
                     r"checkout\s+(--\s+)?\.|branch\s+-D|stash\s+(drop|clear)", joined):
            return Risk.DANGEROUS, "operación git que puede perder trabajo"
        if sub == "push":
            return Risk.DANGEROUS, "publica cambios en un servidor remoto"
        return Risk.MODIFY, "operación git"
    if base in ("find", "fd", "fdfind", "locate"):
        if "-delete" in args:
            return Risk.DANGEROUS, "find -delete"
        for flag in ("-exec", "-execdir", "-ok", "-okdir", "-x", "--exec", "-X"):
            if flag in args:
                rest = args[args.index(flag) + 1:]
                rest = [a for a in rest if a not in ("{}", ";", "+", "\\;")]
                if rest and os.path.basename(rest[0]) in ("rm", "shred", "unlink"):
                    return Risk.DANGEROUS, "find -exec rm"
                inner = _classify_segment(rest, depth + 1) if rest else (Risk.MODIFY, "")
                return max(inner[0], Risk.MODIFY), f"find -exec: {inner[1]}"
        if any(a.startswith(("-fprint", "-fls")) for a in args):
            return Risk.MODIFY, "find escribe archivos"
        return Risk.SAFE, "búsqueda"
    if base == "sed":
        script = " ".join(a for a in args if not a.startswith("-"))
        # GNU sed: la orden «e» ejecuta comandos y «w» escribe archivos
        if re.search(r"(^|[;{}\s\d$])e(\s|$)|/[gipI\d]*e[gipI\d]*(\s|;|}|$)|(^|[;{}\s])w\s+\S", script):
            return Risk.ELEVATED, "sed con órdenes que ejecutan comandos o escriben archivos"
        if "i" in short or "--in-place" in long_:
            return _worst((Risk.MODIFY, "edita archivos"),
                          *[write_path_risk(p) for p in pos[1:]])
        return Risk.SAFE, "filtro de texto"
    if base == "sort":
        return (Risk.MODIFY, "sort -o") if "o" in short else (Risk.SAFE, "ordena")
    if base == "tee":
        return _worst((Risk.MODIFY, "escribe archivos"), *[write_path_risk(p) for p in pos])
    if base in ("cp", "mv", "install", "ln", "touch", "mkdir"):
        dest = pos[-1:] if base in ("cp", "mv", "install", "ln") else pos
        r = _worst((Risk.MODIFY, "crea o mueve archivos"), *[write_path_risk(p) for p in dest])
        if base in ("mv", "cp") and dest and norm(dest[0]) == "/dev/null" and base == "mv":
            return Risk.DANGEROUS, "mover a /dev/null destruye los archivos"
        if base == "mv":
            for p in pos[:-1]:
                d = delete_path_risk(p)
                if d[0] == Risk.BLOCKED:
                    return d
        return r
    if base in ("ip", "nmcli", "bridge", "iw", "rfkill", "ethtool"):
        mutating = {"add", "del", "delete", "set", "flush", "change", "replace", "up",
                    "down", "connect", "disconnect", "modify", "on", "off", "block",
                    "unblock", "import", "edit", "reload", "hotspot", "rescan"}
        if set(pos) & mutating:
            return Risk.MODIFY, "cambia la configuración de red"
        return Risk.SAFE, "consulta de red"
    if base == "nvidia-smi":
        bad = [a for a in args if a.startswith("-") and not a.startswith(
            ("--query", "--format", "-q", "-L", "--list", "-i", "--id", "-x", "-h",
             "--help", "--version"))]
        return (Risk.ELEVATED, "cambia ajustes de la GPU") if bad else (Risk.SAFE, "consulta GPU")
    if base == "top":
        return (Risk.SAFE, "procesos") if "b" in short else (Risk.MODIFY, "interactivo")
    if base == "hostname":
        return (Risk.SAFE, "consulta") if not pos else (Risk.ELEVATED, "cambia el nombre")

    # --- intérpretes y código arbitrario -----------------------------------
    if base in INTERPRETERS or re.match(r"^python\d(\.\d+)?$", base):
        if base in ("awk", "gawk"):
            prog = " ".join(args)
            if not re.search(r"system\s*\(|\|\s*\"|>\s*\"|getline\s*<|-f\b|-i\b", prog):
                return Risk.SAFE, "filtro de texto"
        if base in ("bash", "sh", "zsh", "dash") and "c" in short and depth < 3:
            idx = next((i for i, a in enumerate(args)
                        if a.startswith("-") and "c" in a and not a.startswith("--")), None)
            if idx is not None and idx + 1 < len(args):
                inner = classify_command(args[idx + 1], depth + 1)
                return max(inner[0], Risk.MODIFY), inner[1]
        if base in ("python", "python3") and (set(args) & {"--version", "-V"}):
            return Risk.SAFE, "versión"
        return Risk.ELEVATED, f"ejecuta código arbitrario ({base})"
    if "/" in base or base.endswith((".sh", ".py", ".run", ".AppImage")):
        return Risk.ELEVATED, "ejecuta un script o binario local"

    # --- lectura -----------------------------------------------------------
    if base in _SUB_SAFE and _SUB_SAFE[base] is not None:
        if (not pos and base in _BARE_OK) or sub in _SUB_SAFE[base] \
                or (set(args) & _SUB_SAFE[base]):
            return Risk.SAFE, "consulta"
        return Risk.MODIFY, f"{base} {sub}".strip()
    if base in READ_ONLY:
        if base == "mount" and pos:
            return Risk.ELEVATED, "monta un sistema de archivos"
        if base == "date" and (short & {"s"} or "--set" in long_):
            return Risk.ELEVATED, "cambia la hora"
        return Risk.SAFE, "solo lectura"
    return Risk.MODIFY, f"comando no clasificado ({base})"


_FORK_BOMB = re.compile(r":\s*\(\s*\)\s*\{[^}]*:\s*\|\s*:[^}]*\}")
_PIPE_TO_SHELL = re.compile(
    r"\b(curl|wget|fetch|aria2c)\b[^;&]*\|\s*(sudo\s+|pkexec\s+)?"
    r"((ba|z|da|fi)?sh|python3?|perl|node|ruby)\b")
_SELF = re.compile(r"\bnodiss(\.cli)?\s+(approve|reject|mode|autopilot|setup|bar|chat)\b|nodiss-autopilot")
_DYNAMIC = re.compile(r"\$\(|`|<\(|>\(|\$\{[^}]*[:#%/]")


def classify_command(cmd: str, depth: int = 0, cwd: str | None = None) -> tuple[Risk, str]:
    """Clasifica una línea de shell completa. Toma el peor caso de sus partes."""
    if cwd:
        token = _cwd.set(norm(cwd))
        try:
            return classify_command(cmd, depth)
        finally:
            _cwd.reset(token)
    cmd = cmd.strip()
    if not cmd:
        return Risk.SAFE, "vacío"
    if _FORK_BOMB.search(cmd):
        return Risk.BLOCKED, "bomba fork"
    if _SELF.search(cmd):
        return Risk.BLOCKED, "NoDiss no puede darse órdenes ni permisos a sí mismo"
    try:
        tokens = _tokenize(cmd)
    except ValueError:
        return Risk.DANGEROUS, "no pude analizar el comando (comillas sin cerrar)"
    segs, redirs, flags = _segments(tokens)

    results = [_classify_segment(s, depth) for s in segs] or [(Risk.SAFE, "vacío")]
    for target in redirs:
        if target.isdigit():
            continue
        results.append(write_path_risk(target))
    if re.search(r"/dev/(tcp|udp)/", cmd):
        results.append((Risk.DANGEROUS, "abre una conexión de red desde la shell"))
    if _PIPE_TO_SHELL.search(cmd):
        results.append((Risk.DANGEROUS, "descarga y ejecuta código de internet"))
    if "heredoc" in flags:
        results.append((Risk.MODIFY, "usa heredoc"))
    if _DYNAMIC.search(cmd) or "subshell" in flags:
        # No podemos saber qué se expandirá: clasificamos el interior a ojo.
        if depth < 3:
            for groups in re.findall(r"\$\(([^()]*)\)|`([^`]*)`", cmd):
                for inner_cmd in groups:
                    if inner_cmd:
                        results.append(classify_command(inner_cmd, depth + 1))
        results.append((Risk.MODIFY, "usa sustitución de comandos"))
    # Lectura de secretos, aunque sea con un comando de solo lectura.
    for seg in segs:
        for t in seg[1:]:
            if not t.startswith("-") and is_secret_path(t):
                results.append((Risk.DANGEROUS, f"accede a credenciales ({t})"))
    risk, why = _worst(*results)
    if risk > Risk.SAFE and any(f in cmd for f in _FIRMWARE_PATHS):
        return Risk.BLOCKED, "toca el firmware/BIOS del equipo"
    if risk > Risk.SAFE and touches_protected(cmd):
        return Risk.BLOCKED, "intenta modificar la política de NoDiss o los privilegios del sistema"
    for t in tokens:
        if BLOCK_DEVICE.match(t) and risk > Risk.SAFE and risk < Risk.DANGEROUS:
            risk, why = Risk.DANGEROUS, f"opera sobre un disco ({t})"
    return risk, why
