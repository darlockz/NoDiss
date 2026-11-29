"""Barra de NoDiss: una consola tranquila que flota sobre el escritorio.

Meta+Espacio la abre. Escribes lo que quieres y NoDiss lo hace: cada paso queda
anotado como en un registro (qué hizo, si salió bien y cuánto tardó) y la
respuesta va debajo. La conversación se conserva hasta Ctrl+N. Las acciones que
necesitan permiso aparecen en una tarjeta con el riesgo a la vista.
"""
from __future__ import annotations

import html
import json
import math
import os
import re
import sys
import threading
import time
from pathlib import Path

from PyQt6.QtCore import QEvent, QObject, QPointF, QRectF, Qt, QThread, QTimer, pyqtClassInfo, pyqtSignal, pyqtSlot
from PyQt6.QtDBus import QDBusConnection
from PyQt6.QtGui import (QAction, QActionGroup, QBrush, QColor, QGuiApplication, QIcon, QKeySequence,
                         QPainter, QPen, QRadialGradient, QShortcut)
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from PyQt6.QtWidgets import (QApplication, QFrame, QGraphicsDropShadowEffect, QHBoxLayout,
                             QLabel, QLineEdit, QMenu, QPushButton, QScrollArea,
                             QSystemTrayIcon, QVBoxLayout, QWidget)

from . import config as config_mod
from .agent import Agent
from .audit import Pending

html_escape = html.escape
from .llm import LLMClient, LLMError
from .policy import MODES

MODE_NAMES = {"ask": "preguntar", "auto": "automático", "autopilot": "piloto"}
MODE_HELP = {"ask": "Pide permiso antes de cambiar cualquier cosa",
             "auto": "Hace cambios simples solo; pregunta lo delicado",
             "autopilot": "Solo pregunta ante acciones peligrosas"}

SANS = "'Noto Sans', 'Inter', 'DejaVu Sans', sans-serif"
MONO = "'Hack', 'JetBrains Mono', 'Noto Sans Mono', 'DejaVu Sans Mono', monospace"

# Un solo color de señal; el resto, grises. El riesgo usa ámbar y rojo.
DARK = dict(bg="#15171A", raised="#1D2024", fg="#E8EAED", dim="#8B9096", faint="#5A5F66",
            line="#2A2E33", accent="#3DDC97", accent_fg="#0B1F16", ok="#3DDC97", bad="#FF6B6B",
            warn="#F5B54A")
LIGHT = dict(bg="#F7F6F2", raised="#EFEDE6", fg="#1C1D1F", dim="#5F6368", faint="#9AA0A6",
             line="#E0DDD3", accent="#0B7A5A", accent_fg="#FFFFFF", ok="#0B7A5A", bad="#C62828",
             warn="#B26A00")


def risk_color(p: dict, risk: str) -> str:
    return {"modifica": p["accent"], "elevado": p["warn"], "peligroso": p["bad"]}.get(risk, p["dim"])


# Temas: un fondo, sus grises y un solo color de señal (el de la presencia).
THEMES = {
    "grafito": DARK,
    "papel": LIGHT,
    "noche": dict(bg="#0F1626", raised="#17213A", fg="#E6ECF7", dim="#8A97B3", faint="#56627E",
                  line="#243152", accent="#5CC8FF", accent_fg="#04121C", ok="#5CC8FF", bad="#FF7A85",
                  warn="#FFC46B"),
    "bosque": dict(bg="#121A15", raised="#19241D", fg="#E3EDE5", dim="#89A091", faint="#55695B",
                   line="#24332A", accent="#A6E36B", accent_fg="#13200A", ok="#A6E36B", bad="#FF8370",
                   warn="#F2C14E"),
    "ámbar": dict(bg="#0D0B07", raised="#17130C", fg="#FFD9A0", dim="#B08850", faint="#6E5530",
                  line="#2A2214", accent="#FFB000", accent_fg="#1A1200", ok="#FFB000", bad="#FF6040",
                  warn="#FFE066"),
    "sakura": dict(bg="#FBF4F6", raised="#F3E6EB", fg="#2B1F24", dim="#7A6068", faint="#B89CA6",
                   line="#EAD5DD", accent="#D6457A", accent_fg="#FFFFFF", ok="#2E8B6A", bad="#C62828",
                   warn="#B26A00"),
}
THEME_NAMES = ["sistema"] + list(THEMES)


def palette(name: str | None = None) -> dict:
    """Colores del tema elegido; «sistema» sigue el modo claro u oscuro del escritorio."""
    if name in THEMES:
        return THEMES[name]
    try:
        dark = QGuiApplication.styleHints().colorScheme() == Qt.ColorScheme.Dark
    except AttributeError:
        dark = QGuiApplication.palette().window().color().lightness() < 128
    return DARK if dark else LIGHT


class Presence(QWidget):
    """El «cuerpo» de NoDiss: una luz pequeña que deja ver qué está haciendo.

    reposo: el núcleo respira despacio · pensando: tres partículas orbitan ·
    trabajando: un anillo con un segmento por paso · esperando permiso: ámbar,
    late más rápido · error: rojo un momento · hecho: un destello que se abre ·
    sin modelo: apagada (solo el contorno).
    """

    def __init__(self, parent=None, size=30):
        super().__init__(parent)
        self.setFixedSize(size, size)
        self.p = DARK
        self.state = "idle"
        self.steps = 0
        self.t = 0.0
        self.flash = 0.0                 # destello o error que se apaga solo
        self.flash_color = None
        self.animate = True
        # Quieto en reposo (el punto flotante): repintar ~12 veces por segundo una ventana
        # translúcida hacía que parpadeara a ratos (NVIDIA + Wayland). Se anima al trabajar.
        self.still_when_idle = False
        self.glow = False                    # el punto flotante: una luz con halo, sin fondo
        self._timer = QTimer(self, timeout=self._tick)
        self._last = time.time()
        self.mirrors: list[Presence] = []    # copias que siguen su estado (el punto flotante)
        self.setToolTip("NoDiss")

    def set_palette(self, p):
        self.p = p
        for m in self.mirrors:
            m.set_palette(p)
        self.update()

    def set_animate(self, on: bool):
        for w in [self, *self.mirrors]:
            w.animate = on
        self.set_state(self.state)

    def set_state(self, state: str, steps: int | None = None):
        for m in self.mirrors:
            m.set_state(state, steps)
        if state in ("done", "error"):
            self.flash, self.flash_color = 1.0, self.p["ok"] if state == "done" else self.p["bad"]
            state = "idle"
        self.state = state
        if steps is not None:
            self.steps = steps
        self.setToolTip({"idle": "NoDiss · en reposo", "thinking": "NoDiss · pensando",
                         "working": "NoDiss · trabajando", "waiting": "NoDiss · espera tu permiso",
                         "offline": "NoDiss · modelo no disponible"}.get(self.state, "NoDiss"))
        self._ensure_timer()
        self.update()

    def _ensure_timer(self):
        busy = self.state in ("thinking", "working", "waiting") or self.flash > 0
        if not self.animate or not self.isVisible() or (self.still_when_idle and not busy):
            self._timer.stop()
            return
        self._timer.start(33 if busy else 80)        # en reposo, pocas veces por segundo

    def showEvent(self, ev):
        self._ensure_timer()
        super().showEvent(ev)

    def hideEvent(self, ev):
        self._timer.stop()
        super().hideEvent(ev)

    def _tick(self):
        now = time.time()
        dt, self._last = min(0.1, now - self._last), now
        self.t += dt
        if self.flash > 0:
            self.flash = max(0.0, self.flash - dt * 1.6)
            if self.flash == 0:
                self._ensure_timer()
        self.update()

    def paintEvent(self, ev):
        qp = QPainter(self)
        qp.setRenderHint(QPainter.RenderHint.Antialiasing)
        w = self.width()
        c = QPointF(w / 2, w / 2)
        base = QColor(self.p["warn"] if self.state == "waiting" else self.p["accent"])
        if self.state == "offline":
            qp.setPen(QPen(QColor(self.p["faint"]), 1.5))
            qp.drawEllipse(c, w * 0.18, w * 0.18)
            return
        speed = {"idle": 0.9, "thinking": 2.2, "working": 2.0, "waiting": 4.0}.get(self.state, 1)
        moving = self.animate and not (self.still_when_idle and self.state == "idle")
        breath = 0.5 + 0.5 * math.sin(self.t * speed) if moving else 0.6
        alpha = lambda col, a: QColor(col.red(), col.green(), col.blue(), max(0, min(255, int(a))))
        qp.setPen(Qt.PenStyle.NoPen)
        if self.glow:
            # Luz flotante: resplandor amplio y suave, anillo tenue y un núcleo brillante con reflejo.
            halo = QRadialGradient(c, w * 0.5)
            for stop, a in ((0, 170), (0.22, 135 + 40 * breath), (0.5, 55 + 25 * breath), (1, 0)):
                halo.setColorAt(stop, alpha(base, a))
            qp.setBrush(QBrush(halo))
            qp.drawEllipse(c, w * 0.5, w * 0.5)
            qp.setBrush(Qt.BrushStyle.NoBrush)
            qp.setPen(QPen(alpha(base.lighter(140), 70 + 40 * breath), max(1.0, w * 0.012)))
            qp.drawEllipse(c, w * 0.3, w * 0.3)
            qp.setPen(Qt.PenStyle.NoPen)
            r = w * (0.15 + 0.015 * breath)
            core = QRadialGradient(QPointF(c.x() - r * 0.35, c.y() - r * 0.4), r * 1.5)
            core.setColorAt(0, QColor(255, 255, 255, 245))
            core.setColorAt(0.35, base.lighter(160))
            core.setColorAt(1, base.darker(115))
            qp.setBrush(QBrush(core))
            qp.drawEllipse(c, r, r)
        else:
            # halo
            halo = QRadialGradient(c, w * 0.5)
            halo.setColorAt(0, alpha(base, 40 + 50 * breath))
            halo.setColorAt(1, alpha(base, 0))
            qp.setBrush(QBrush(halo))
            qp.drawEllipse(c, w * 0.5, w * 0.5)
            # núcleo
            r = w * (0.17 + 0.03 * breath)
            core = QRadialGradient(QPointF(c.x() - r * 0.3, c.y() - r * 0.3), r * 1.4)
            core.setColorAt(0, QColor(base).lighter(150))
            core.setColorAt(1, base)
            qp.setBrush(QBrush(core))
            qp.drawEllipse(c, r, r)
        # pensando: partículas en órbita
        if self.state == "thinking":
            qp.setBrush(QColor(self.p["fg"]))
            for k in range(3):
                a = self.t * 3.0 + k * 2 * math.pi / 3
                qp.drawEllipse(QPointF(c.x() + math.cos(a) * w * 0.36, c.y() + math.sin(a) * w * 0.36),
                               w * 0.045, w * 0.045)
        # trabajando: anillo con un segmento por paso y un barrido que gira
        if self.state == "working":
            rect = QRectF(w * 0.08, w * 0.08, w * 0.84, w * 0.84)
            n = max(1, min(self.steps, 12))
            span = 360 / 12
            qp.setBrush(Qt.BrushStyle.NoBrush)
            for k in range(n):
                col = QColor(base)
                col.setAlpha(220)
                qp.setPen(QPen(col, w * 0.07, cap=Qt.PenCapStyle.RoundCap))
                qp.drawArc(rect, int((90 - k * span - 4) * 16), int(-(span - 8) * 16))
            sweep = QColor(self.p["fg"])
            sweep.setAlpha(120)
            qp.setPen(QPen(sweep, w * 0.04, cap=Qt.PenCapStyle.RoundCap))
            qp.drawArc(rect, int(-self.t * 300 * 16) % (360 * 16), 50 * 16)
        # destello de fin o de error
        if self.flash > 0 and self.flash_color:
            col = QColor(self.flash_color)
            col.setAlpha(int(200 * self.flash))
            qp.setBrush(Qt.BrushStyle.NoBrush)
            qp.setPen(QPen(col, w * 0.06))
            rr = w * (0.2 + 0.28 * (1 - self.flash))
            qp.drawEllipse(c, rr, rr)


class Orb(QWidget):
    """La barra minimizada: un punto flotante con la presencia de NoDiss.

    Clic: abre la barra · arrastrar: lo mueve · botón derecho: menú. Sigue el
    estado de la barra, así que se ve si NoDiss trabaja o espera permiso. En
    Wayland una ventana no puede colocarse sola: el compositor la arrastra
    (startSystemMove) y una regla de KWin recuerda dónde se dejó."""

    TITLE = "NoDiss · punto"
    SIZE = 76                  # con sitio para el resplandor de la luz
    clicked = pyqtSignal()

    def __init__(self, bar: "NoDissBar"):
        super().__init__()
        self.bar = bar
        self.setWindowTitle(self.TITLE)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool |
                            Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setFixedSize(self.SIZE, self.SIZE)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setToolTip("NoDiss · clic para abrir, arrastra para mover")
        self.presence = Presence(self, self.SIZE)
        self.presence.still_when_idle = True
        self.presence.glow = True
        self.presence.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self._press = None
        self.wayland = QGuiApplication.platformName().startswith("wayland")

    def mousePressEvent(self, ev):
        if ev.button() == Qt.MouseButton.LeftButton:
            self._press = ev.globalPosition()

    def mouseMoveEvent(self, ev):
        if self._press is not None and \
                (ev.globalPosition() - self._press).manhattanLength() > QApplication.startDragDistance():
            self._press = None
            self.windowHandle().startSystemMove()

    def mouseReleaseEvent(self, ev):
        if self._press is not None and ev.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        self._press = None

    def contextMenuEvent(self, ev):
        menu = QMenu(self)
        menu.addAction("Abrir NoDiss", self.clicked.emit)
        # Sin «quitar» aquí: se pulsaba sin querer y el punto desaparecía (se desactiva en ⚙).
        menu.addAction("Salir de NoDiss", QApplication.quit)
        menu.exec(ev.globalPos())

    def place(self) -> None:
        """Fuera de Wayland coloca el punto donde se dejó (o abajo a la derecha)."""
        if self.wayland:
            return
        screen = QGuiApplication.primaryScreen().availableGeometry()
        x, y = orb_pos(config_mod.load())
        self.move(*((x, y) if x >= 0 else (screen.right() - self.SIZE - 24, screen.bottom() - self.SIZE - 96)))

    def hideEvent(self, ev):
        if not self.wayland and not ev.spontaneous():
            config_mod.set_user_value("ui", "orb_pos", f"{self.x()},{self.y()}")
        super().hideEvent(ev)


# Wayland no deja que una ventana se coloque sola: este script de KWin pone el punto encima
# de todo y en su sitio (y la barra en el suyo, sin forzarla encima: tapaba otras ventanas
# al hacer clic fuera), devuelve el foco a la ventana que lo tenía y, al soltar el punto tras
# arrastrarlo, avisa a la barra por D-Bus para que guarde la posición. No toca la
# configuración de KWin: vive mientras dura la sesión.
KWIN_SCRIPT = """
const pos = {x: %d, y: %d};
let last = workspace.activeWindow;
const isOrb = w => w && w.resourceClass == "org.nodiss.bar" && w.caption == "%s";
const isBar = w => w && w.resourceClass == "org.nodiss.bar" && w.caption == "NoDiss";
let orb = null;
function at(w, x, y) {
    const a = workspace.clientArea(KWin.MaximizeArea, w), g = w.frameGeometry;
    w.frameGeometry = {x: Math.max(a.x, Math.min(x(a, g), a.x + a.width - g.width)),
        y: Math.max(a.y, Math.min(y(a, g), a.y + a.height - g.height)), width: g.width, height: g.height};
}
const placeOrb = w => at(w, (a, g) => pos.x < 0 ? a.x + a.width - g.width - 24 : pos.x,
                            (a, g) => pos.y < 0 ? a.y + a.height - g.height - 24 : pos.y);
function setup(w) {
    // Al iniciar sesión el panel puede llegar después que el punto: se recoloca encima de él.
    if (w && w.dock && orb && pos.x < 0) return placeOrb(orb);
    if (isBar(w)) return at(w, (a, g) => a.x + (a.width - g.width) / 2, a => a.y + a.height * 0.2);
    if (!isOrb(w)) return;
    orb = w;
    w.keepAbove = true; w.skipTaskbar = true; w.skipSwitcher = true; w.skipPager = true;
    placeOrb(w);
    w.interactiveMoveResizeFinished.connect(() => {
        pos.x = Math.round(w.frameGeometry.x); pos.y = Math.round(w.frameGeometry.y);
        callDBus("org.nodiss.Bar", "/Bar", "org.nodiss.Bar", "orbMoved", pos.x + "," + pos.y);
    });
}
workspace.windowAdded.connect(setup);
workspace.windowList().forEach(setup);
if (isOrb(last) || isBar(last)) last = null;
workspace.windowRemoved.connect(w => { if (w == last) last = null; if (w == orb) orb = null; });
workspace.windowActivated.connect(w => {
    if (isOrb(w)) { if (last) workspace.activeWindow = last; }
    else if (w && !isBar(w)) last = w;
});
"""


def orb_pos(cfg) -> tuple[int, int]:
    x, _, y = str(cfg.section("ui").get("orb_pos", "")).partition(",")
    return (int(x), int(y)) if x.lstrip("-").isdigit() and y.lstrip("-").isdigit() else (-1, -1)


def load_kwin_script(pos: tuple[int, int]) -> str:
    """Carga (o recarga) el script de KWin del punto flotante."""
    import subprocess

    def call(path, method, *args):
        return subprocess.run(["gdbus", "call", "--session", "--dest", "org.kde.KWin", "--object-path", path,
                               "--method", method, *args], capture_output=True, text=True, timeout=5)
    path = config_mod.data_dir() / "kwin-orb.js"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(KWIN_SCRIPT % (*pos, Orb.TITLE))
        call("/Scripting", "org.kde.kwin.Scripting.unloadScript", "nodiss-orb")
        out = call("/Scripting", "org.kde.kwin.Scripting.loadScript", str(path), "nodiss-orb")
        sid = re.search(r"-?\d+", out.stdout)
        if out.returncode or not sid or int(sid.group()) < 0:
            return "KWin no carga el script"
        call(f"/Scripting/Script{sid.group()}", "org.kde.kwin.Script.run")
        return "cargado"
    except (OSError, subprocess.SubprocessError):
        return "error"


@pyqtClassInfo("D-Bus Interface", "org.nodiss.Bar")
class BarBus(QObject):
    """Recibe del script de KWin dónde se dejó el punto."""

    @pyqtSlot(str)
    def orbMoved(self, pos: str) -> None:
        config_mod.set_user_value("ui", "orb_pos", pos)


def short_model(name: str) -> str:
    """«Qwen3.5-9B-Q4_K_M» → «9B»."""
    m = re.search(r"(\d+(?:\.\d+)?)[bB]\b", name or "")
    return f"{m.group(1)}B" if m else (name or "?")


def stylesheet(p: dict, compact: bool = False) -> str:
    big, mid = (16, 14) if compact else (18, 15)
    return f"""
    * {{ font-family: {SANS}; }}
    #card {{ background: {p['bg']}; border: 1px solid {p['line']}; border-radius: 12px; }}
    QLabel {{ color: {p['fg']}; font-size: 14px; }}
    #brand {{ font-family: {MONO}; font-size: 12px; color: {p['dim']}; }}
    #chip {{ font-family: {MONO}; font-size: 11px; color: {p['dim']}; background: {p['raised']};
             border-radius: 9px; padding: 2px 9px; }}
    #prompt {{ font-family: {MONO}; font-size: 20px; color: {p['accent']}; }}
    #input {{ background: transparent; border: none; color: {p['fg']}; font-size: {big}px;
              padding: 4px 0; selection-background-color: {p['accent']};
              selection-color: {p['accent_fg']}; }}
    #mode {{ font-family: {MONO}; background: {p['raised']}; color: {p['dim']}; border: none;
             border-radius: 9px; padding: 3px 10px; font-size: 11px; }}
    #mode:hover {{ color: {p['fg']}; }}
    #mode::menu-indicator {{ image: none; }}
    #gear {{ background: transparent; color: {p['dim']}; border: none; font-size: 14px; padding: 0 4px; }}
    #gear:hover {{ color: {p['fg']}; }}
    #gear::menu-indicator {{ image: none; }}
    #sep {{ background: {p['line']}; max-height: 1px; min-height: 1px; }}
    #you {{ font-family: {MONO}; color: {p['dim']}; font-size: 13px; padding-top: 6px; }}
    #step {{ font-family: {MONO}; color: {p['dim']}; font-size: 12px; }}
    #answer {{ color: {p['fg']}; font-size: {mid}px; padding: 2px 0 4px 0; }}
    #foot {{ font-family: {MONO}; color: {p['faint']}; font-size: 11px; }}
    #details {{ background: {p['raised']}; border-radius: 10px; padding: 4px 14px 12px 14px;
                font-size: 12px; color: {p['fg']}; }}
    #detailsBox {{ background: transparent; }}
    #confirm {{ background: {p['raised']}; border: none; border-radius: 10px; }}
    #confirmBar {{ border-radius: 2px; min-width: 4px; max-width: 4px; }}
    #confirmTitle {{ font-family: {MONO}; font-size: 13px; }}
    #confirmWhy {{ color: {p['dim']}; font-size: 12px; }}
    QPushButton#allow {{ background: {p['accent']}; color: {p['accent_fg']}; border: 2px solid {p['accent']};
                         border-radius: 7px; padding: 5px 16px; font-size: 13px; font-weight: 600; }}
    QPushButton#deny {{ background: transparent; color: {p['fg']}; border: 2px solid {p['line']};
                        border-radius: 7px; padding: 5px 16px; font-size: 13px; }}
    QPushButton#allow:focus, QPushButton#deny:focus {{ border: 2px solid {p['fg']}; }}
    QScrollArea {{ background: transparent; border: none; }}
    #body {{ background: transparent; }}
    QScrollBar:vertical {{ background: transparent; width: 6px; }}
    QScrollBar::handle:vertical {{ background: {p['line']}; border-radius: 3px; min-height: 24px; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
    QMenu {{ background: {p['bg']}; color: {p['fg']}; border: 1px solid {p['line']};
             border-radius: 8px; padding: 4px; }}
    QMenu::item {{ padding: 6px 16px; border-radius: 4px; }}
    QMenu::item:selected {{ background: {p['raised']}; }}
    """


class Worker(QThread):
    event = pyqtSignal(dict)
    done = pyqtSignal(str)
    confirm = pyqtSignal(dict)

    def __init__(self, agent: Agent, text: str):
        super().__init__()
        self.agent, self.text = agent, text
        self._gate = threading.Event()
        self._answer = False
        agent.on_event = self.event.emit
        agent.approver = self._ask

    def _ask(self, request: dict) -> bool:
        self._gate.clear()
        self.confirm.emit(request)
        self._gate.wait()
        return self._answer

    def answer(self, ok: bool) -> None:
        self._answer = ok
        self._gate.set()

    def run(self) -> None:
        try:
            self.done.emit(self.agent.run(self.text))
        except Exception as e:                       # nunca dejar la barra colgada
            self.done.emit(f"Error interno: {type(e).__name__}: {e}")


class Dictation(QThread):
    """Pasa a texto lo grabado sin congelar la barra."""
    done = pyqtSignal(str, str)                      # texto, error

    def __init__(self, recorder, cfg: dict):
        super().__init__()
        self.recorder, self.cfg = recorder, cfg

    def run(self) -> None:
        from . import voice
        try:
            wav = self.recorder.stop()
            self.done.emit(voice.transcribe(wav, self.cfg), "")
        except voice.VoiceError as e:
            self.done.emit("", str(e))
        except Exception as e:
            self.done.emit("", f"{type(e).__name__}: {e}")
        finally:
            self.recorder.discard()


class Speech(QThread):
    """Sintetiza y reproduce la respuesta sin congelar la barra."""
    failed = pyqtSignal(str)

    def __init__(self, speaker, text: str):
        super().__init__()
        self.speaker, self.text = speaker, text

    def run(self) -> None:
        from . import voice
        try:
            self.speaker.say(self.text)
        except (voice.VoiceError, OSError) as e:
            self.failed.emit(str(e))


class SysStats(QThread):
    """Estado del equipo y del servidor para el panel de detalles (vista ampliada)."""
    result = pyqtSignal(dict)

    def __init__(self, llm):
        super().__init__()
        self.llm = llm

    def run(self):
        import json
        import shutil
        import subprocess
        import urllib.request
        d = {"load": os.getloadavg()[0]}
        try:
            mem = dict(l.split(":", 1) for l in open("/proc/meminfo"))
            kb = lambda k: int(mem[k].split()[0]) // 1024
            d["ram"] = (kb("MemTotal") - kb("MemAvailable"), kb("MemTotal"))
            d["swap"] = kb("SwapTotal") - kb("SwapFree")
        except (OSError, KeyError, ValueError):
            pass
        if shutil.which("nvidia-smi"):
            try:
                out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total,temperature.gpu,"
                                      "utilization.gpu", "--format=csv,noheader,nounits"],
                                     capture_output=True, text=True, timeout=3).stdout.split(",")
                d["gpu"] = tuple(int(float(x)) for x in out[:4])
            except (OSError, subprocess.SubprocessError, ValueError):
                pass
        try:
            with urllib.request.urlopen(self.llm.base_url + "/models", timeout=2) as r:
                models = json.load(r).get("data", [])
            d["loaded"] = [m["id"] for m in models if (m.get("status") or {}).get("value") == "loaded"]
        except (OSError, ValueError):
            d["loaded"] = None
        try:
            d["pending"] = len(Pending(config_mod.data_dir()).list())
        except Exception:
            pass
        self.result.emit(d)


class Health(QThread):
    result = pyqtSignal(bool)

    def __init__(self, llm):
        super().__init__()
        self.llm = llm

    def run(self):
        self.result.emit(self.llm.health())


def local_drop_paths(mime) -> list[str]:
    return list(dict.fromkeys(
        url.toLocalFile() for url in mime.urls()
        if url.isLocalFile() and Path(url.toLocalFile()).is_file()
    ))


class ChatInput(QLineEdit):
    filesDropped = pyqtSignal(list)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            if local_drop_paths(event.mimeData()):
                event.acceptProposedAction()
            else:
                event.ignore()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            self.dragEnterEvent(event)
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        if not event.mimeData().hasUrls():
            super().dropEvent(event)
            return
        paths = local_drop_paths(event.mimeData())
        if paths:
            self.filesDropped.emit(paths)
            event.acceptProposedAction()
        else:
            event.ignore()


class NoDissBar(QWidget):
    WIDTH = 720

    def __init__(self, cfg=None, llm=None, theme: str | None = None):
        super().__init__()
        self.cfg = cfg or config_mod.load()
        ui = self.cfg.section("ui")
        self.theme = theme or str(ui.get("theme", "sistema"))
        self.compact = str(ui.get("density", "normal")) == "compacto"
        self.animate = str(ui.get("animate", True)).lower() not in ("false", "0", "no")
        self.orb_on = str(ui.get("orb", True)).lower() not in ("false", "0", "no")
        self.speak = str(self.cfg.section("voice").get("speak", False)).lower() in ("true", "1", "yes", "si", "sí")
        self.speaker = None
        self.speech: Speech | None = None
        self.WIDTH = 600 if self.compact else 720
        self.llm = llm or LLMClient.from_config(self.cfg)
        self.agent = Agent(self.cfg, self.llm)
        self.agent.stream = True                   # ver la respuesta mientras se genera
        self.draft: QLabel | None = None
        self.draft_text = ""
        self.worker: Worker | None = None
        self.health: Health | None = None
        self.p = palette(self.theme)
        self.healthy: bool | None = None

        self.setWindowTitle("NoDiss")
        self.setAcceptDrops(True)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool |
                            Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedWidth(self.WIDTH + 48)
        self.setStyleSheet(stylesheet(self.p, self.compact))

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 18, 24, 30)
        self.card = QFrame(objectName="card")
        shadow = QGraphicsDropShadowEffect(blurRadius=44, xOffset=0, yOffset=12)
        shadow.setColor(QColor(0, 0, 0, 90))
        self.card.setGraphicsEffect(shadow)
        outer.addWidget(self.card)
        lay = QVBoxLayout(self.card)
        lay.setContentsMargins(20, 12, 20, 12)
        lay.setSpacing(8)

        # cabecera: marca · modelo en uso · modo
        head = QHBoxLayout()
        head.setSpacing(8)
        self.brand = QLabel(objectName="brand")
        self.brand.setTextFormat(Qt.TextFormat.RichText)
        head.addWidget(self.brand)
        head.addStretch(1)
        self.chip = QLabel(objectName="chip")
        self.chip.setToolTip("Modelo que está trabajando")
        head.addWidget(self.chip)
        self.mode_btn = QPushButton(objectName="mode")
        self.mode_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.mode_btn.setAccessibleName("Modo de autonomía")
        menu = QMenu(self)
        for m in MODES:
            act = QAction(f"{MODE_NAMES[m]} — {MODE_HELP[m]}", self)
            act.triggered.connect(lambda _=False, mode=m: self.set_mode(mode))
            menu.addAction(act)
        self.mode_btn.setMenu(menu)
        head.addWidget(self.mode_btn)
        self.gear = QPushButton("⚙", objectName="gear")
        self.gear.setCursor(Qt.CursorShape.PointingHandCursor)
        self.gear.setAccessibleName("Ajustes de la barra")
        self.gear.setMenu(self._settings_menu())
        self.grow = QPushButton("⤢", objectName="gear", toolTip="Ampliar con detalles · ctrl+m")
        self.grow.setCursor(Qt.CursorShape.PointingHandCursor)
        self.grow.setAccessibleName("Ampliar la ventana")
        self.grow.clicked.connect(lambda: self.set_expanded(not self.expanded))
        head.addWidget(self.grow)
        head.addWidget(self.gear)
        lay.addLayout(head)

        # entrada
        row = QHBoxLayout()
        row.setSpacing(10)
        self.presence = Presence(self, 28 if self.compact else 34)
        self.presence.animate = self.animate
        self.presence.set_palette(self.p)
        row.addWidget(self.presence)
        self.input = ChatInput(objectName="input")
        self.input.setPlaceholderText("Escribe o arrastra un archivo")
        self.input.returnPressed.connect(self.submit)
        self.input.filesDropped.connect(self.add_dropped_files)
        self.input.setToolTip("Suelta archivos locales para añadir sus rutas a la petición")
        self.input.setAccessibleName("Petición para NoDiss")
        row.addWidget(self.input, 1)
        lay.addLayout(row)

        self.sep = QFrame(objectName="sep")
        lay.addWidget(self.sep)

        # registro de la conversación
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.body = QWidget(objectName="body")
        self.body_lay = QVBoxLayout(self.body)
        self.body_lay.setContentsMargins(0, 0, 0, 0)
        self.body_lay.setSpacing(4)
        self.body_lay.addStretch(1)
        self.scroll.setWidget(self.body)
        self.scroll.viewport().setAcceptDrops(True)
        self.scroll.viewport().installEventFilter(self)
        mid = QHBoxLayout()
        mid.setSpacing(14)
        mid.addWidget(self.scroll, 1)
        self.details = QLabel(objectName="details", wordWrap=True)
        self.details.setTextFormat(Qt.TextFormat.RichText)
        self.details.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.details.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.details_box = QScrollArea(objectName="detailsBox", widgetResizable=True)
        self.details_box.setFrameShape(QFrame.Shape.NoFrame)
        self.details_box.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.details_box.setFixedWidth(350)
        self.details_box.setWidget(self.details)
        mid.addWidget(self.details_box)
        lay.addLayout(mid)

        # tarjeta de permiso: franja de color según el riesgo
        self.confirm_box = QFrame(objectName="confirm")
        cb = QHBoxLayout(self.confirm_box)
        cb.setContentsMargins(0, 0, 14, 0)
        cb.setSpacing(12)
        self.confirm_bar = QFrame(objectName="confirmBar")
        cb.addWidget(self.confirm_bar)
        cl = QVBoxLayout()
        cl.setContentsMargins(0, 12, 0, 12)
        cl.setSpacing(4)
        self.confirm_title = QLabel(objectName="confirmTitle", wordWrap=True)
        self.confirm_title.setTextFormat(Qt.TextFormat.RichText)
        self.confirm_why = QLabel(objectName="confirmWhy", wordWrap=True)
        self.confirm_why.setTextFormat(Qt.TextFormat.PlainText)
        cl.addWidget(self.confirm_title)
        cl.addWidget(self.confirm_why)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        self.deny_btn = QPushButton("No  ·  Esc", objectName="deny")
        self.allow_btn = QPushButton("Permitir  ·  ⏎", objectName="allow")
        self.deny_btn.clicked.connect(lambda: self.resolve(False))
        self.allow_btn.clicked.connect(lambda: self.resolve(True))
        buttons.addWidget(self.deny_btn)
        buttons.addWidget(self.allow_btn)
        cl.addLayout(buttons)
        cb.addLayout(cl, 1)
        lay.addWidget(self.confirm_box)

        foot = QHBoxLayout()
        self.status = QLabel("comprobando el modelo…", objectName="foot")
        self.status.setTextFormat(Qt.TextFormat.RichText)
        self.hint = QLabel(objectName="foot")
        foot.addWidget(self.status)
        foot.addStretch(1)
        foot.addWidget(self.hint)
        lay.addLayout(foot)

        QShortcut(QKeySequence("Ctrl+N"), self, activated=self.new_chat)
        QShortcut(QKeySequence("Ctrl+D"), self, activated=self.toggle_dictation)
        QShortcut(QKeySequence("Ctrl+M"), self, activated=lambda: self.set_expanded(not self.expanded))
        self.expanded = False
        self.sys: dict = {}
        self.turn: dict = {}                       # cifras de la petición en curso o la última
        self.files: list = []                      # archivos tocados en esta conversación
        self.stats_thread: SysStats | None = None
        self._stats_timer = QTimer(self, interval=3000, timeout=self._poll_stats)
        self.recorder = None
        self.dictation: Dictation | None = None
        self.last_step: QLabel | None = None
        self.steps = 0
        self._step_t0 = 0.0
        self._turn_t0 = 0.0
        self._refresh_mode()
        self._set_model(getattr(self.llm, "model", ""))
        self.confirm_box.hide()
        self._set_content_visible(False)
        self.orb = Orb(self)
        self.orb.clicked.connect(self.toggle)
        self.presence.mirrors.append(self.orb.presence)
        self.presence.set_animate(self.animate)
        self.presence.set_palette(self.p)
        self._paint_hint()
        self.details_box.hide()
        if str(ui.get("expanded", False)).lower() in ("true", "1", "yes"):
            self.set_expanded(True, save=False)

    # -- ajustes ------------------------------------------------------------
    def _settings_menu(self) -> QMenu:
        menu = QMenu(self)
        themes = menu.addMenu("Tema")
        group = QActionGroup(self)
        for name in THEME_NAMES:
            act = QAction(name.capitalize(), self, checkable=True, checked=(name == self.theme))
            act.triggered.connect(lambda _=False, n=name: self.set_theme(n))
            group.addAction(act)
            themes.addAction(act)
        size = menu.addMenu("Tamaño")
        sgroup = QActionGroup(self)
        for label, compact in (("Normal", False), ("Compacto", True)):
            act = QAction(label, self, checkable=True, checked=(compact == self.compact))
            act.triggered.connect(lambda _=False, c=compact: self.set_compact(c))
            sgroup.addAction(act)
            size.addAction(act)
        anim = QAction("Animación", self, checkable=True, checked=self.animate)
        anim.triggered.connect(self.set_animate)
        menu.addAction(anim)
        orb = QAction("Al cerrar, dejar un punto flotante", self, checkable=True, checked=self.orb_on)
        orb.triggered.connect(self.set_orb)
        menu.addAction(orb)
        talk = QAction("Leer las respuestas en voz alta", self, checkable=True, checked=self.speak)
        talk.triggered.connect(self.set_speak)
        menu.addAction(talk)
        langs = menu.addMenu("Idioma del dictado")
        lgroup = QActionGroup(self)
        current = str(self.cfg.section("voice").get("language", "es"))
        for code, label in (("es", "Español"), ("en", "English"), ("auto", "Automático (detecta el idioma)")):
            act = QAction(label, self, checkable=True, checked=(code == current))
            act.triggered.connect(lambda _=False, c=code: self.set_dictation_language(c))
            lgroup.addAction(act)
            langs.addAction(act)
        return menu

    def set_theme(self, name: str) -> None:
        self.theme = name
        config_mod.set_user_value("ui", "theme", name)
        self.p = palette(name)
        self.setStyleSheet(stylesheet(self.p, self.compact))
        self.presence.set_palette(self.p)
        self.orb.update()
        self._paint_hint()
        self._paint_brand(bool(self.worker))
        self.gear.setMenu(self._settings_menu())

    def set_compact(self, compact: bool) -> None:
        self.compact = compact
        config_mod.set_user_value("ui", "density", "compacto" if compact else "normal")
        self.WIDTH = 600 if compact else 720
        self.setFixedWidth(self.WIDTH + 48)
        self.presence.setFixedSize(*(2 * [28 if compact else 34]))
        self.setStyleSheet(stylesheet(self.p, compact))
        self.gear.setMenu(self._settings_menu())
        self._fit()

    def set_dictation_language(self, code: str) -> None:
        config_mod.set_user_value("voice", "language", code)
        self.cfg = config_mod.load()
        self.status.setText({"es": "dictado en español", "en": "dictation in English",
                             "auto": "dictado: detecta el idioma"}[code])
        self.gear.setMenu(self._settings_menu())

    def set_speak(self, on: bool) -> None:
        from . import voice
        self.speak = bool(on)
        if self.speak:
            missing = voice.find_tts(self.cfg.section("voice"))["missing"]
            if missing:
                self.speak = False
                self.status.setText("para leer en voz alta falta " + " y ".join(missing))
                self.gear.setMenu(self._settings_menu())
                return
        else:
            self._hush()
        config_mod.set_user_value("voice", "speak", self.speak)

    def _hush(self) -> None:
        if self.speaker is not None:
            self.speaker.stop()

    def _say(self, text: str) -> None:
        from . import voice
        if self.speaker is None:
            self.speaker = voice.Speaker(self.cfg.section("voice"))
        if self.speech is not None and self.speech.isRunning():
            self.speech.wait(3000)
        self.speech = Speech(self.speaker, text)
        self.speech.failed.connect(self.status.setText)
        self.speech.start()

    def set_animate(self, on: bool) -> None:
        self.animate = bool(on)
        config_mod.set_user_value("ui", "animate", self.animate)
        self.presence.set_animate(self.animate)

    def set_orb(self, on: bool) -> None:
        self.orb_on = bool(on)
        config_mod.set_user_value("ui", "orb", self.orb_on)
        self.gear.setMenu(self._settings_menu())
        self._paint_hint()
        if not self.orb_on:
            self.orb.hide()
        elif not self.isVisible():
            self.minimize()

    def _paint_hint(self) -> None:
        self.hint.setText(f"esc {'minimiza' if self.orb_on else 'cierra'} · ctrl+n nueva · ctrl+d dictar · ctrl+m amplía")

    def minimize(self) -> None:
        """Oculta la barra; si la persona lo quiere, queda el punto flotante."""
        self.hide()
        if self.orb_on and not self.orb.isVisible():
            self.orb.place()
            self.orb.show()

    def showEvent(self, ev) -> None:
        self.orb.hide()
        super().showEvent(ev)

    # -- apariencia ---------------------------------------------------------
    def _paint_brand(self, busy: bool = False) -> None:
        dot = self.p["warn"] if busy else (self.p["accent"] if self.healthy is not False else self.p["bad"])
        self.brand.setText(f"<span style='color:{dot}'>●</span>&nbsp; nodiss")

    def _set_model(self, name: str, coding: bool = False) -> None:
        self.chip.setText(short_model(name) + (" · código" if coding else ""))

    def _refresh_mode(self) -> None:
        self.cfg = config_mod.load()
        self.agent.cfg = self.cfg
        self.mode_btn.setText(MODE_NAMES[self.cfg.mode] + " ▾")
        self.mode_btn.setToolTip(MODE_HELP[self.cfg.mode])
        self._paint_brand(bool(self.worker))

    def set_mode(self, mode: str) -> None:
        if self.worker:
            return
        config_mod.set_user_mode(mode)
        self._refresh_mode()
        if self.cfg.mode != mode:
            self.status.setText(f"el sistema limita el modo a «{MODE_NAMES[self.cfg.max_mode]}»")
        self.agent.reset()
        self._set_model(self.agent.base_model)

    def _set_content_visible(self, on: bool) -> None:
        on = on or self.expanded
        self.sep.setVisible(on)
        self.scroll.setVisible(on)
        self._fit()

    # -- vista ampliada -----------------------------------------------------
    def set_expanded(self, on: bool, save: bool = True) -> None:
        """Ventana grande: la conversación ocupa casi toda la pantalla y a la derecha se ven
        el modelo, las cifras de la petición, el equipo y los archivos tocados."""
        self.expanded = bool(on)
        if save:
            config_mod.set_user_value("ui", "expanded", self.expanded)
        screen = QGuiApplication.primaryScreen().availableGeometry()
        was = self.isVisible()
        if was:
            self.hide()                             # en Wayland, KWin la recoloca al volver
        self.grow.setText("⤡" if self.expanded else "⤢")
        self.details_box.setVisible(self.expanded)
        if self.expanded:
            self.setFixedSize(min(1500, int(screen.width() * 0.8)) + 48, int(screen.height() * 0.82))
            self.scroll.setMinimumHeight(0)
            self.scroll.setMaximumHeight(16777215)
            self._stats_timer.start()
            self._poll_stats()
        else:
            self.setMinimumSize(0, 0)
            self.setMaximumSize(16777215, 16777215)
            self.setFixedWidth(self.WIDTH + 48)
            self._stats_timer.stop()
        self._set_content_visible(self.body_lay.count() > 1)
        self._paint_details()
        if was:
            self.show()
            self.activateWindow()
            self.input.setFocus()
            QTimer.singleShot(50, self._fit)

    def _poll_stats(self) -> None:
        if not (self.expanded and self.isVisible()) or (self.stats_thread and self.stats_thread.isRunning()):
            return
        self.stats_thread = SysStats(self.llm)
        self.stats_thread.result.connect(self._on_stats)
        self.stats_thread.start()

    def _on_stats(self, d: dict) -> None:
        self.sys = d
        self._paint_details()

    def _paint_details(self) -> None:
        if not self.expanded:
            return
        p, t, d = self.p, self.turn, self.sys
        dim = lambda x: f"<span style='color:{p['dim']}'>{x}</span>"
        row = lambda k, v: f"<tr><td style='color:{p['dim']};padding-right:10px'>{k}</td><td>{v}</td></tr>"
        sec = lambda title, rows: (f"<p style='font-family:{MONO};font-size:11px;color:{p['faint']};"
                                   f"margin:10px 0 2px 0'>{title.upper()}</p><table>{''.join(rows)}</table>")
        bar = lambda used, total: (f"{used:,} / {total:,} MB ({100 * used // max(1, total)} %)".replace(",", "."))
        ctx = int(self.cfg.section("llm").get("context", 32768))
        loaded = d.get("loaded")
        server = (dim("comprobando…") if not d else "<span style='color:%s'>no responde</span>" % p["bad"]
                  if loaded is None else ", ".join(loaded) or dim("ninguno cargado"))
        html = sec("Modelo", [row("en uso", html_escape(short_model(t.get("model") or getattr(self.llm, "model", "")))),
                              row("cargado", server)])
        if t:
            gen, read = t.get("gen_tps"), t.get("read_tps")
            html += sec("Esta petición", [
                row("pasos", f"{t.get('step', 0)} de {t.get('max_steps', '?')}"),
                row("tiempo", f"{(t.get('end') or time.time()) - t.get('start', time.time()):.1f} s".replace(".", ",")),
                row("tokens generados", f"{t.get('gen', 0):,}".replace(",", ".")),
                row("velocidad", (f"{gen:.0f} tok/s generando" if gen else "—")
                    + (f" · {read:.0f} leyendo" if read else "")),
                row("contexto usado", f"{t.get('ctx', 0):,} de {ctx:,} tokens".replace(",", ".")
                    + f" ({100 * t.get('ctx', 0) // max(1, ctx)} %)")])
        sysrows = []
        if "ram" in d:
            sysrows.append(row("RAM", bar(*d["ram"]) + (f" · swap {d['swap']:,} MB".replace(",", ".") if d.get("swap") else "")))
        if "gpu" in d:
            used, total, temp, util = d["gpu"]
            sysrows.append(row("gráfica", f"{bar(used, total)} · {temp} °C · {util} %"))
        if "load" in d:
            sysrows.append(row("carga CPU", f"{d['load']:.1f}".replace(".", ",")))
        html += sec("Equipo", sysrows or [row("", dim("comprobando…"))])
        html += sec("Autonomía", [row("modo", MODE_NAMES[self.cfg.mode]),
                                  row("techo", MODE_NAMES.get(self.cfg.max_mode, self.cfg.max_mode)),
                                  row("pendientes", str(d.get("pending", "—")))])
        if self.files:
            html += sec("Archivos tocados", [row("", html_escape(f)) for f in self.files[-10:]])
        html += sec("Atajos", [row("ctrl+m", "ampliar / reducir"), row("ctrl+n", "conversación nueva"),
                               row("ctrl+d", "dictar"), row("esc", "cancelar o minimizar")])
        self.details.setText(html)

    def _fit(self) -> None:
        if self.expanded:
            width = self.scroll.viewport().width() - 4
            for i in range(self.body_lay.count()):
                w = self.body_lay.itemAt(i).widget()
                if w is not None:
                    w.setFixedWidth(max(200, width))
            QTimer.singleShot(0, lambda: self.scroll.verticalScrollBar().setValue(
                self.scroll.verticalScrollBar().maximum()))
            return
        width = self.WIDTH - 40 - 10                 # tarjeta menos márgenes y barra
        need = 0
        for i in range(self.body_lay.count()):
            w = self.body_lay.itemAt(i).widget()
            if w is not None:
                w.setFixedWidth(width)
                h = w.heightForWidth(width)
                need += (h if h > 0 else w.sizeHint().height()) + self.body_lay.spacing()
        self.scroll.setFixedHeight(max(0, min(420, need + 6)))
        self.card.layout().activate()
        self.layout().activate()
        self.setFixedHeight(self.layout().totalSizeHint().height())
        QTimer.singleShot(0, lambda: self.scroll.verticalScrollBar().setValue(
            self.scroll.verticalScrollBar().maximum()))

    def _add(self, widget: QWidget) -> None:
        self.body_lay.insertWidget(self.body_lay.count() - 1, widget)
        self._set_content_visible(True)

    def _label(self, name: str, text: str, rich: bool = False) -> QLabel:
        lab = QLabel(text, objectName=name, wordWrap=True)
        lab.setTextFormat(Qt.TextFormat.RichText if rich else Qt.TextFormat.PlainText)
        self._add(lab)
        return lab

    def _step_html(self, glyph: str, color: str, text: str, secs: float | None = None) -> str:
        t = f"<span style='color:{self.p['faint']}'>&nbsp;&nbsp;{secs:.1f} s</span>".replace(".", ",") if secs is not None else ""
        return (f"<span style='color:{color}'>{glyph}</span>&nbsp;&nbsp;"
                f"{html.escape(text)}{t}")

    def _step(self, glyph: str, color: str, text: str) -> QLabel:
        return self._label("step", self._step_html(glyph, color, text), rich=True)

    def clear(self) -> None:
        while self.body_lay.count() > 1:
            item = self.body_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.last_step = None
        self.draft = None
        self._set_content_visible(False)

    # -- flujo --------------------------------------------------------------
    def eventFilter(self, watched, event):
        kind = event.type()
        if kind in (QEvent.Type.DragEnter, QEvent.Type.DragMove, QEvent.Type.Drop):
            if watched is self.scroll.viewport() and event.mimeData().hasUrls():
                if kind == QEvent.Type.Drop:
                    self.dropEvent(event)
                else:
                    self.dragEnterEvent(event)
                return event.isAccepted()
        return super().eventFilter(watched, event)

    def dragEnterEvent(self, event):
        if self.input.isEnabled() and local_drop_paths(event.mimeData()):
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        paths = local_drop_paths(event.mimeData())
        if self.input.isEnabled() and paths:
            self.add_dropped_files(paths)
            event.acceptProposedAction()
        else:
            event.ignore()

    def add_dropped_files(self, paths: list[str]) -> None:
        # The local agent receives the paths in the draft on Enter.
        text = self.input.text().rstrip()
        references = ", ".join(json.dumps(path, ensure_ascii=False) for path in paths)
        self.input.setText(f"{text}  Archivos locales: {references}" if text
                           else f"Archivos locales: {references}")
        self.input.setFocus()

    def submit(self) -> None:
        text = self.input.text().strip()
        if not text or self.worker:
            return
        self._hush()                                # al pedir otra cosa, deja de leer la anterior
        self._label("you", f"› {text}")
        self.input.clear()
        self.input.setEnabled(False)
        self.input.setPlaceholderText("trabajando…  esc cancela")
        self._turn_t0 = time.time()
        self.worker = Worker(self.agent, text)
        self.worker.event.connect(self.on_event)
        self.worker.confirm.connect(self.on_confirm)
        self.worker.done.connect(self.on_done)
        self._paint_brand(busy=True)
        self.status.setText("trabajando…")
        self.steps = 0
        self.turn = {"start": time.time()}
        self._paint_details()
        self.presence.set_state("thinking", 0)
        self.worker.start()

    def on_event(self, e: dict) -> None:
        t = e["type"]
        if t == "stats":
            tm, us = e.get("timings") or {}, e.get("usage") or {}
            self.turn.update(model=e.get("model"), step=e.get("step"), max_steps=e.get("max_steps"),
                             gen=self.turn.get("gen", 0) + (us.get("completion_tokens") or tm.get("predicted_n") or 0),
                             gen_tps=tm.get("predicted_per_second"), read_tps=tm.get("prompt_per_second"),
                             ctx=us.get("prompt_tokens") or (tm.get("prompt_n", 0) + tm.get("cache_n", 0)))
            self._paint_details()
            return
        if t == "tool_start" and e.get("tool") in ("write_file", "edit_file"):
            path = next((w for w in e.get("summary", "").split() if w.startswith(("/", "~"))), "")
            if path and path not in self.files:
                self.files.append(path)
        if t == "tool_start" and self.draft is not None:
            self._drop_draft()                     # era texto previo a una herramienta
        if t == "tool_start":
            self.steps += 1
            self.presence.set_state("working", self.steps)
        elif t == "thinking" and self.presence.state != "waiting":
            self.presence.set_state("thinking")
        if t == "tool_start":
            self._step_t0 = time.time()
            self.last_step = self._step("◌", self.p["faint"], e["summary"])
        elif t == "tool_end" and self.last_step:
            glyph, color = ("✓", self.p["ok"]) if e["ok"] else ("✗", self.p["bad"])
            self.last_step.setText(self._step_html(glyph, color, e["summary"], time.time() - self._step_t0))
            self.last_step = None
        elif t == "denied":
            label = {"deny": "bloqueado", "queue": "en cola", "deny_user": "no permitido"}
            self._step("⊘", self.p["bad"], f"{label.get(e['decision'], 'denegado')}: {e['summary']}")
            self.presence.set_state("error")
        elif t == "model":
            self._set_model(e.get("model", ""), coding=True)
        elif t == "delta":                         # la respuesta va apareciendo
            if self.draft is None:
                self.draft = self._label("answer", "")
                self.draft_text = ""
            self.draft_text += e.get("text", "")
            self.draft.setText(self.draft_text)
            self._fit()

    def on_confirm(self, req: dict) -> None:
        color = risk_color(self.p, req["risk"])
        self.confirm_bar.setStyleSheet(f"background: {color};")
        self.confirm_title.setText(f"<span style='color:{color}'>{html.escape(req['risk'])}</span>"
                                   f"&nbsp;&nbsp;{html.escape(req['summary'])}")
        self.confirm_why.setText(req["reason"])
        self.confirm_box.show()
        self.presence.set_state("waiting")
        self.status.setText("esperando tu permiso")
        self._fit()
        (self.deny_btn if req["risk"] == "peligroso" else self.allow_btn).setFocus()

    def resolve(self, ok: bool) -> None:
        self.confirm_box.hide()
        self.presence.set_state("thinking")
        self.status.setText("trabajando…")
        self._fit()
        if self.worker:
            self.worker.answer(ok)

    def _drop_draft(self) -> None:
        if self.draft is not None:
            self.body_lay.removeWidget(self.draft)
            self.draft.deleteLater()
            self.draft = None

    def on_done(self, text: str) -> None:
        self._drop_draft()                         # la respuesta final manda
        ans = self._label("answer", text)
        ans.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        if self.worker:
            self.worker.wait(2000)
        self.worker = None
        self.confirm_box.hide()
        self.input.setEnabled(True)
        self.input.setPlaceholderText("¿Algo más?")
        self.presence.set_state("done")
        self.input.setFocus()
        self._paint_brand()
        if self.speak:
            self._say(text)
        if self._turn_t0:
            self.status.setText(f"listo en {time.time() - self._turn_t0:.1f} s".replace(".", ","))
        self.turn["end"] = time.time()
        self._paint_details()
        self._fit()

    # -- dictado ------------------------------------------------------------
    def toggle_dictation(self) -> None:
        """Ctrl+D empieza a grabar; otra vez Ctrl+D lo pasa a texto en la entrada."""
        from . import voice
        if self.worker or self.dictation:
            return
        vcfg = self.cfg.section("voice")
        if self.recorder is None:
            if not vcfg.get("enabled", True):
                self.status.setText("el dictado está apagado en la configuración")
                return
            missing = voice.find(vcfg)["missing"]
            if missing:
                self.status.setText("para dictar falta " + " y ".join(missing))
                return
            rec = voice.Recorder(vcfg)
            try:
                rec.start()
            except (voice.VoiceError, OSError) as e:
                self.status.setText(str(e))
                return
            self.recorder = rec
            # Los auriculares Bluetooth tardan ~1,5 s en abrir el micrófono: hasta que llega
            # sonido, lo que se diga se pierde. Se avisa de cuándo empezar a hablar.
            self.input.setPlaceholderText("preparando el micrófono…  esc descarta")
            self.status.setText("preparando el micrófono…")
            self.presence.set_state("thinking", 0)
            self._mic_t0 = time.time()
            QTimer.singleShot(50, self._poll_mic)
            QTimer.singleShot(int(vcfg.get("max_seconds", 120)) * 1000, self._dictation_timeout)
            return
        rec, self.recorder = self.recorder, None
        self.status.setText("pasando a texto…")
        self.dictation = Dictation(rec, vcfg)
        self.dictation.done.connect(self._on_dictation)
        self.dictation.start()

    def _poll_mic(self) -> None:
        if self.recorder is None:
            return
        if self.recorder.ready() or time.time() - self._mic_t0 > 4:
            self.input.setPlaceholderText("escuchando…  ctrl+d termina · esc descarta")
            self.status.setText("escuchando… habla ahora" if self.recorder.ready()
                                else "el micrófono no da sonido: revisa que esté conectado")
            return
        QTimer.singleShot(50, self._poll_mic)

    def _dictation_timeout(self) -> None:
        if self.recorder is not None and not self.dictation:
            self.toggle_dictation()

    def _cancel_dictation(self) -> bool:
        if self.recorder is None:
            return False
        self.recorder.discard()
        self.recorder = None
        self.input.setPlaceholderText("¿Qué hacemos?")
        self.status.setText("dictado descartado")
        self.presence.set_state("idle")
        return True

    def _on_dictation(self, text: str, error: str) -> None:
        if self.dictation:
            self.dictation.wait(2000)
        self.dictation = None
        self.input.setPlaceholderText("¿Qué hacemos?")
        self.presence.set_state("idle")
        if error or not text:
            self.status.setText(error or "no se entendió nada")
            return
        before = self.input.text().strip()
        self.input.setText((before + " " + text).strip())
        self.input.setFocus()
        self.status.setText("dictado listo · intro para enviar")

    def new_chat(self) -> None:
        if not self.worker:
            self.agent.reset()
            self.turn, self.files = {}, []
            self.clear()
            self._paint_details()
            self._set_model(self.agent.base_model)
            self.input.setPlaceholderText("¿Qué hacemos?")

    def _on_health(self, ok: bool) -> None:
        self.healthy = ok
        if not self.worker:
            self.presence.set_state("idle" if ok else "offline")
        self._paint_brand(bool(self.worker))
        self.status.setText("modelo local listo" if ok else
                            f"<span style='color:{self.p['bad']}'>modelo no disponible</span> · "
                            "«nodiss status» en una terminal")

    def check_health(self) -> None:
        if self.health and self.health.isRunning():
            return
        self.health = Health(self.llm)
        self.health.result.connect(self._on_health)
        self.health.start()

    def toggle(self) -> None:
        if self.isVisible() and self.isActiveWindow():
            self.minimize()
            return
        self._refresh_mode()
        self.show()
        screen = QGuiApplication.primaryScreen().availableGeometry()
        self.move(screen.center().x() - self.width() // 2,
                  screen.top() + int(screen.height() * 0.2))
        self.raise_()
        self.activateWindow()
        self.input.setFocus()
        self.check_health()

    def keyPressEvent(self, ev) -> None:
        if ev.key() == Qt.Key.Key_Escape:
            if self.confirm_box.isVisible():
                self.resolve(False)
            elif self._cancel_dictation():
                pass
            elif self.speaker is not None and self.speaker.speaking:
                self._hush()
            elif self.worker:
                self.agent.cancel()
            else:
                self.minimize()
        else:
            super().keyPressEvent(ev)


_ACTION = "['org.nodiss.bar.desktop','_launch','NoDiss','Abrir NoDiss']"
META_SPACE = 0x10000000 | 0x20


def ensure_shortcut() -> str:
    """Registra Meta+Espacio en KDE si nuestro lanzador no tiene atajo y la tecla está libre.

    KDE solo lee kglobalshortcutsrc al iniciar sesión: tras instalar o migrar, el
    atajo no existía hasta volver a entrar. No pisa un atajo que la persona haya
    cambiado ni una tecla que use otro programa."""
    import shutil
    import subprocess
    if not shutil.which("gdbus"):
        return "sin gdbus"

    def call(method, *args):
        return subprocess.run(["gdbus", "call", "--session", "--dest", "org.kde.kglobalaccel",
                               "--object-path", "/kglobalaccel", "--method",
                               f"org.kde.KGlobalAccel.{method}", *args],
                              capture_output=True, text=True, timeout=5)
    try:
        call("doRegister", _ACTION)
        mine = call("shortcut", _ACTION)
        if mine.returncode != 0:
            return "kglobalaccel no responde"
        if re.search(r"\d", mine.stdout):
            return "ya tiene atajo"
        taken = call("getGlobalShortcutsByKey", str(META_SPACE))
        if "'" in taken.stdout:                   # otro componente la usa
            return "Meta+Espacio ocupado"
        call("setForeignShortcut", _ACTION, f"[{META_SPACE}]")
        return "registrado"
    except (OSError, subprocess.SubprocessError):
        return "error"


def main(argv=None) -> int:
    name = f"nodiss-bar-{os.getuid()}"
    probe = QLocalSocket()
    probe.connectToServer(name)
    if probe.waitForConnected(300):             # ya hay una barra: que se muestre
        probe.write(b"expand" if argv and "--expand" in argv else b"toggle")
        probe.flush()
        probe.waitForBytesWritten(300)
        return 0
    app = QApplication(sys.argv[:1])
    app.setApplicationName("NoDiss")
    app.setDesktopFileName("org.nodiss.bar")
    app.setQuitOnLastWindowClosed(False)
    try:
        bar = NoDissBar()
    except LLMError as e:
        print(f"nodiss: {e}", file=sys.stderr)
        return 1
    threading.Thread(target=ensure_shortcut, daemon=True).start()
    if bar.orb.wayland:                         # antes de mostrar el punto por primera vez
        bus = QDBusConnection.sessionBus()
        bar.bus = BarBus()
        bus.registerService("org.nodiss.Bar")
        bus.registerObject("/Bar", bar.bus, QDBusConnection.RegisterOption.ExportAllSlots)
        load_kwin_script(orb_pos(bar.cfg))
    QLocalServer.removeServer(name)
    server = QLocalServer()
    server.listen(name)
    def on_message():
        # «toggle» (otra vez `nodiss bar`) o «expand» (`nodiss bar --expand`: ampliar o reducir).
        sock = server.nextPendingConnection()
        sock.waitForReadyRead(300)
        if bytes(sock.readAll()).strip() == b"expand":
            if not bar.isVisible():
                bar.toggle()
            bar.set_expanded(not bar.expanded)
        else:
            bar.toggle()
    server.newConnection.connect(on_message)

    if QSystemTrayIcon.isSystemTrayAvailable():
        tray = QSystemTrayIcon(QIcon.fromTheme("nodiss", QIcon.fromTheme("system-search")), app)
        tray.setToolTip("NoDiss")
        menu = QMenu()
        menu.addAction("Abrir NoDiss", bar.toggle)
        menu.addAction("Salir", app.quit)
        tray.setContextMenu(menu)
        tray.activated.connect(lambda reason: bar.toggle()
                               if reason == QSystemTrayIcon.ActivationReason.Trigger else None)
        tray.show()
    if argv and "--hidden" in argv:
        bar.minimize()
    else:
        bar.toggle()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
