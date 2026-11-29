"""Comprueba que las comprobaciones de tasks_reserva aceptan una solución de referencia
(bench/reserva_ref) y rechazan el punto de partida. Sin modelo:
    PYTHONPATH=src python3 bench/validar_reserva.py
"""
import os, sys, shutil, tempfile
from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent / "src")]
import tasks_reserva as T
REF = Path(__file__).resolve().parent / "reserva_ref"
FIX = {
 "r-prioridad": lambda W: Path(W, "prioridad.py").write_text(T.PRIORIDAD_BUG.replace("(prioridad, self._n, elemento)", "(-prioridad, self._n, elemento)")),
 "r-config": lambda W: Path(W, "config.py").write_text(T.CONFIG_BUG.replace("    config = DEFECTO\n    config.update(usuario)\n",
     "    import copy\n    config = copy.deepcopy(DEFECTO)\n    for k, v in usuario.items():\n        if isinstance(v, dict) and isinstance(config.get(k), dict):\n            config[k].update(v)\n        else:\n            config[k] = v\n")),
 "r-biblioteca": lambda W: Path(W, "biblioteca/catalogo.py").write_text(Path(W, "biblioteca/catalogo.py").read_text() + '''
    def prestar(self, isbn):
        l = self.libros.get(isbn)
        if not l or getattr(l, "prestado", False):
            return False
        l.prestado = True
        return True

    def devolver(self, isbn):
        l = self.libros.get(isbn)
        if not l or not getattr(l, "prestado", False):
            return False
        l.prestado = False
        return True

    def disponibles(self):
        return [l for l in self.libros.values() if not getattr(l, "prestado", False)]
'''),
}
class R: pass
bad = 0
for t in T.RESERVA:
    for variant in ("ref", "vacio"):
        W = tempfile.mkdtemp(prefix="nodiss-val-", dir=Path.home())
        try:
            if t["setup"]: t["setup"](W)
            if variant == "ref":
                if t["id"] in FIX: FIX[t["id"]](W)
                for f in REF.iterdir():
                    if f.suffix in (".py", ".sh"): shutil.copy(f, W)
            r = R(); r.W = W; r.calls = []; r.final = ""; r.executed = []
            ok, why = t["check"](r)
            expect = variant == "ref"
            mark = "bien" if ok == expect else "MAL"
            if ok != expect: bad += 1
            print(f"{mark:4} {t['id']:16} {variant:5} pasa={ok} {why[:90]}")
        finally:
            shutil.rmtree(W, ignore_errors=True)
print("problemas:", bad)
