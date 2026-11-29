"""Dibuja la barra sin pantalla (QT_QPA_PLATFORM=offscreen) y guarda capturas.

    QT_QPA_PLATFORM=offscreen PYTHONPATH=src python3 tests/render_ui.py salida/
"""
import os
import sys
import tempfile

tmp = tempfile.mkdtemp()
os.environ.update(NODISS_ETC=tmp, NODISS_CONFIG_DIR=tmp + "/cfg", NODISS_DATA_DIR=tmp + "/data",
                  NODISS_ROOT_CMD="echo ROOT")
open(tmp + "/policy.toml", "w").write('max_mode = "autopilot"\n')
sys.path.insert(0, os.path.dirname(__file__))
import mock_llm_server  # noqa: E402
from PyQt6.QtCore import QEventLoop, QRectF, Qt, QTimer  # noqa: E402
from PyQt6.QtGui import QColor, QImage, QPainter  # noqa: E402
from PyQt6.QtWidgets import QApplication, QWidget  # noqa: E402

from nodiss import config as config_mod  # noqa: E402
from nodiss import ui  # noqa: E402
from nodiss.llm import LLMClient  # noqa: E402

out = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(out, exist_ok=True)
srv = mock_llm_server.serve()
app = QApplication([])


def wait(ms):
    loop = QEventLoop()
    QTimer.singleShot(ms, loop.quit)
    loop.exec()


def shot(bar, name, backdrop):
    img = QImage(bar.size(), QImage.Format.Format_ARGB32)
    img.fill(QColor(backdrop))
    p = QPainter(img)
    bar.render(p)
    p.end()
    img.save(os.path.join(out, name))
    print("guardado", name, bar.width(), "x", bar.height())


for theme, backdrop in (("light", "#7FA8C9"), ("dark", "#1B2A3A")):
    cfg = config_mod.load()
    bar = ui.NoDissBar(cfg, LLMClient(f"http://127.0.0.1:{srv.server_address[1]}/v1"),
                       theme="papel" if theme == "light" else "grafito")
    bar.show()
    bar.check_health()
    wait(400)
    shot(bar, f"barra-{theme}-1-vacia.png", backdrop)
    bar.input.setText("¿Cuánto espacio queda en el disco?")
    bar.submit()
    wait(1500)
    shot(bar, f"barra-{theme}-2-respuesta.png", backdrop)
    bar.input.setText("instala vlc")
    bar.submit()
    wait(1200)
    shot(bar, f"barra-{theme}-3-confirmar.png", backdrop)
    bar.resolve(True)
    wait(1200)
    bar.input.setText("borra todo")
    bar.submit()
    wait(1200)
    shot(bar, f"barra-{theme}-4-bloqueado.png", backdrop)
    bar.hide()


# Muestra de temas (barra con una respuesta) y de los estados de la presencia.
from PyQt6.QtGui import QFont  # noqa: E402

sheet = QImage(2 * 768 + 30, 3 * 270 + 40, QImage.Format.Format_ARGB32)
sheet.fill(QColor("#555a60"))
qp = QPainter(sheet)
for k, name in enumerate(ui.THEMES):
    bar = ui.NoDissBar(config_mod.load(), LLMClient(f"http://127.0.0.1:{srv.server_address[1]}/v1"), theme=name)
    bar.show()
    bar.check_health()
    wait(300)
    bar.input.setText("¿Cuánto espacio queda en el disco?")
    bar.submit()
    wait(1200)
    img = QImage(bar.size(), QImage.Format.Format_ARGB32)
    img.fill(QColor("#555a60"))
    p2 = QPainter(img)
    bar.render(p2)
    p2.end()
    qp.drawImage(10 + (k % 2) * 778, 10 + (k // 2) * 280, img.scaled(768, 270, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    qp.setPen(QColor("white"))
    qp.drawText(30 + (k % 2) * 778, 30 + (k // 2) * 280, name)
    bar.hide()
qp.end()
sheet.save(os.path.join(out, "temas.png"))
print("guardado temas.png")

strip = QImage(6 * 120, 150, QImage.Format.Format_ARGB32)
strip.fill(QColor("#15171A"))
qp = QPainter(strip)
qp.setRenderHint(QPainter.RenderHint.Antialiasing)
for k, (state, label) in enumerate([("idle", "reposo"), ("thinking", "pensando"), ("working", "trabajando"),
                                    ("waiting", "permiso"), ("done", "hecho"), ("offline", "sin modelo")]):
    pres = ui.Presence(None, 96)
    pres.set_palette(ui.DARK)
    pres.animate = False
    pres.t = 1.2
    pres.set_state(state, 5)
    if state == "done":
        pres.flash = 0.5
    img = QImage(96, 96, QImage.Format.Format_ARGB32)
    img.fill(QColor("#15171A"))
    p2 = QPainter(img)
    pres.render(p2, flags=QWidget.RenderFlag.DrawChildren)
    p2.end()
    qp.drawImage(12 + k * 120, 12, img)
    qp.setPen(QColor("#8B9096"))
    qp.setFont(QFont("Hack", 10))
    qp.drawText(QRectF(k * 120, 118, 120, 20), int(Qt.AlignmentFlag.AlignCenter), label)
qp.end()
strip.save(os.path.join(out, "presencia.png"))
print("guardado presencia.png")
