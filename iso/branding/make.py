"""Genera las imágenes de la marca NoDiss para el instalador y el arranque de la ISO.

    QT_QPA_PLATFORM=offscreen python3 iso/branding/make.py

Mismo dibujo que system/nodiss.svg (sin QtSvg: son tres formas) y colores del tema grafito."""
import os
from pathlib import Path

from PyQt6.QtCore import QPointF, QRectF, Qt
from PyQt6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter, QPainterPath, QPen

BG, RAISED, FG, DIM, ACCENT = "#15171A", "#1D2024", "#E8EAED", "#8B9096", "#3DDC97"
OUT = Path(__file__).parent / "nodiss"


def logo(qp: QPainter, x: float, y: float, size: float, fill: str = RAISED) -> None:
    k = size / 64
    qp.setPen(Qt.PenStyle.NoPen)
    qp.setBrush(QColor(fill))
    qp.drawRoundedRect(QRectF(x, y, size, size), 14 * k, 14 * k)
    chevron = QPainterPath(QPointF(x + 19 * k, y + 21 * k))
    chevron.lineTo(x + 31 * k, y + 32 * k)
    chevron.lineTo(x + 19 * k, y + 43 * k)
    qp.setPen(QPen(QColor(ACCENT), 6 * k, cap=Qt.PenCapStyle.RoundCap, join=Qt.PenJoinStyle.RoundJoin))
    qp.setBrush(Qt.BrushStyle.NoBrush)
    qp.drawPath(chevron)
    qp.setPen(Qt.PenStyle.NoPen)
    qp.setBrush(QColor(FG))
    qp.drawRoundedRect(QRectF(x + 35 * k, y + 39 * k, 12 * k, 5 * k), 2.5 * k, 2.5 * k)


def text(qp, x, y, w, size, color, s, bold=False, align=Qt.AlignmentFlag.AlignLeft):
    qp.setFont(QFont("Noto Sans", size, QFont.Weight.Bold if bold else QFont.Weight.Normal))
    qp.setPen(QColor(color))
    qp.drawText(QRectF(x, y, w, size * 2.2), align | Qt.AlignmentFlag.AlignVCenter, s)


def image(w, h, draw, name, bg=BG):
    img = QImage(w, h, QImage.Format.Format_ARGB32)
    img.fill(QColor(bg) if bg else Qt.GlobalColor.transparent)
    qp = QPainter(img)
    qp.setRenderHint(QPainter.RenderHint.Antialiasing)
    qp.setRenderHint(QPainter.RenderHint.TextAntialiasing)
    draw(qp)
    qp.end()
    img.save(str(OUT / name))


def card(qp, w, h, title, lines):
    logo(qp, 40, 40, 72)
    text(qp, 132, 44, w - 170, 26, FG, title, bold=True)
    text(qp, 132, 88, w - 170, 13, DIM, "Debian 13 · KDE Plasma · modelo de lenguaje local")
    qp.setPen(QPen(QColor(RAISED), 2))
    qp.drawLine(40, 140, w - 40, 140)
    for i, s in enumerate(lines):
        qp.setBrush(QColor(ACCENT))
        qp.setPen(Qt.PenStyle.NoPen)
        qp.drawEllipse(QPointF(48, 178 + i * 46), 4, 4)
        text(qp, 64, 162 + i * 46, w - 100, 15, FG, s)


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QGuiApplication([])
    OUT.mkdir(exist_ok=True)
    image(256, 256, lambda qp: logo(qp, 8, 8, 240, BG), "logo.png", bg=None)
    image(457, 300, lambda qp: (logo(qp, 168, 46, 120),
                                text(qp, 0, 186, 457, 26, FG, "NoDiss OS", True, Qt.AlignmentFlag.AlignHCenter),
                                text(qp, 0, 236, 457, 12, DIM, "Tu equipo, manejado en tu idioma",
                                     align=Qt.AlignmentFlag.AlignHCenter)), "welcome.png")
    image(800, 480, lambda qp: card(qp, 800, 480, "Instalando NoDiss OS", [
        "Pídele cosas al equipo con Meta+Espacio, o dictando con Ctrl+D.",
        "El modelo corre en tu gráfica: nada de lo que haces sale del equipo.",
        "Antes de cambiar algo delicado, NoDiss te pide permiso.",
        "Al terminar, «sudo nodiss setup» elige el modelo para tu hardware."]), "slide1.png")
    # Arriba: el menú de arranque se dibuja encima, en la mitad de abajo.
    image(800, 600, lambda qp: (logo(qp, 345, 40, 110),
                                text(qp, 0, 166, 800, 30, FG, "NoDiss OS", True, Qt.AlignmentFlag.AlignHCenter),
                                text(qp, 0, 218, 800, 13, DIM, "Debian 13 · KDE Plasma · modelo de lenguaje local",
                                     align=Qt.AlignmentFlag.AlignHCenter)), "splash.png")
