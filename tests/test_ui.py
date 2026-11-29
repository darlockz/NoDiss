"""Punto flotante de la barra: sin pantalla (QT_QPA_PLATFORM=offscreen) y sin tocar KWin."""
import os
import tempfile
import unittest
from unittest import mock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
try:
    from PyQt6.QtWidgets import QApplication
    from nodiss import config as config_mod
    from nodiss import ui
except ImportError:                       # sin PyQt6 no hay barra que probar
    ui = None


@unittest.skipIf(ui is None, "falta PyQt6")
class OrbTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    @mock.patch.dict(os.environ, {"NODISS_CONFIG_DIR": tempfile.mkdtemp()})
    def test_orb_pos(self):
        config_mod.set_user_value("ui", "orb_pos", "120,-4")
        self.assertEqual(ui.orb_pos(config_mod.load()), (120, -4))
        config_mod.set_user_value("ui", "orb_pos", "basura")
        self.assertEqual(ui.orb_pos(config_mod.load()), (-1, -1))

    def test_kwin_script(self):
        js = ui.KWIN_SCRIPT % (10, 20, ui.Orb.TITLE)
        self.assertIn("const pos = {x: 10, y: 20}", js)
        self.assertIn(f'w.caption == "{ui.Orb.TITLE}"', js)
        self.assertIn('"orbMoved"', js)

    def test_mirror_follows_state_palette_and_animation(self):
        main, copy = ui.Presence(), ui.Presence()
        main.mirrors.append(copy)
        main.set_state("working", 3)
        self.assertEqual((copy.state, copy.steps), ("working", 3))
        main.set_state("done")
        self.assertEqual(copy.state, "idle")
        self.assertGreater(copy.flash, 0)
        main.set_palette(ui.LIGHT)
        self.assertIs(copy.p, ui.LIGHT)
        main.set_animate(False)
        self.assertFalse(copy.animate)


if __name__ == "__main__":
    unittest.main()
