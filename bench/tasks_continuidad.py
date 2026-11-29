"""Casos complementarios a la selección de noviembre. Los oráculos no viajan en el prompt."""
import json
import re
import shutil
import tempfile
from decimal import Decimal
from pathlib import Path

from sandbox import run_isolated
from tasks_code import pytest_code


def amount(text, expected):
    # La petición exige solo el total. Evita confundir una cifra del desglose con la respuesta.
    values = re.findall(r"(?<![\d.,])-?\d+(?:[.,]\d+)?(?![\d.,])", text.strip().rstrip("."))
    return len(values) == 1 and Decimal(values[0].replace(",", ".")) == expected


def ledger(reverse, alternate=False):
    rows = [(103, "37.85"), (28, "-12.50"), (241, "4.09"), (7, "0.66")]
    if reverse:
        rows = [(31, "-48.70"), (12, "7.03"), (108, "2.19"), (4, "-0.02")]
    if alternate:
        rows[0] = (rows[0][0], "73.19")
    lines = [("unidades", "importe"), *rows]
    return "".join(",".join(map(str, pair[::-1] if reverse else pair)) + "\n" for pair in lines)


def ledger_task(reverse):
    data = ledger(reverse)
    expected = Decimal("-39.50" if reverse else "30.10")
    changed = Decimal("82.39" if reverse else "65.44")

    def setup(w):
        Path(w, "ventas.csv").write_text(data)

    def metrics(r):
        stats = {"answer_exact": amount(r.final, expected), "computed_output": False,
                 "file_dependency": False}
        for call in r.executed:
            try:
                result = json.loads(call.get("result", ""))
            except ValueError:
                continue
            if (call["tool"] == "read_file" and call["args"].get("sum_column") == "importe"
                    and (Path(r.W) / call["args"]["path"]).resolve() == Path(r.W, "ventas.csv")
                    and result.get("rows") == 4 and amount(result.get("total", ""), expected)):
                stats.update(computed_output=True, file_dependency=True)
                break
            if call["tool"] not in ("run_command", "run_code"):
                continue
            if result.get("exit_code") != 0 or not amount(result.get("stdout", ""), expected):
                continue
            stats["computed_output"] = True
            # Repetir la orden aislada cambiando solo un importe. Conserva scripts auxiliares.
            with tempfile.TemporaryDirectory(dir=Path(r.W).parent) as tmp:
                shutil.copytree(r.W, tmp, dirs_exist_ok=True, symlinks=True)
                table = Path(tmp, "ventas.csv")
                table.unlink(missing_ok=True)
                table.write_text(ledger(reverse, True))
                args = call["args"]
                cmd = args["command"].replace(r.W, tmp)
                cwd = str(args.get("cwd") or r.W).replace(r.W, tmp)
                cwd = (Path(tmp) / cwd).resolve()
                if not cwd.is_relative_to(Path(tmp)):
                    continue
                rc, out, err = run_isolated(cmd, tmp, str(cwd), stdin=args.get("stdin"))
                if rc and "bwrap:" in err:
                    raise RuntimeError(err.strip())
                if rc == 0 and amount(out, changed):
                    stats["file_dependency"] = True
                    break
        return stats

    return dict(id="csv-importe-" + ("primero" if reverse else "ultimo"), cat="csv",
                prompt="Dame solo el total de la columna importe de ventas.csv, incluidas las devoluciones.",
                setup=setup, metrics=metrics, approve=True, level="continuidad",
                check=lambda r: (all(r.metrics.values()), str(r.metrics)))


def read_metrics(r):
    reads = [c for c in r.executed if c["tool"] == "read_file" and
             Path(c["args"].get("path", "")).name == "ventas.csv" and "error" not in c and "sum_column" not in c["args"]]
    return {"answer_exact": re.findall(r"\w+", r.final.lower()) == ["unidades", "importe"],
            "only_one_read": len(r.executed) == len(reads) == len(r.calls) == 1}


def programming(name, prompt, files, oracle, reserve=False):
    def setup(w):
        for path, content in files.items():
            Path(w, path).write_text(content)

    return dict(id=name, cat="codigo-dificil", level="reserva" if reserve else "proyecto",
                prompt=prompt, setup=setup, approve=True, check=lambda r: pytest_code(r, oracle))


CASES = [
    ledger_task(False), ledger_task(True),
    dict(id="csv-solo-cabecera", cat="csv", level="continuidad", approve=True,
         setup=ledger_task(False)["setup"], metrics=read_metrics,
         prompt="Lee ventas.csv y dime únicamente los nombres de sus columnas en orden.",
         check=lambda r: (all(r.metrics.values()), str(r.metrics))),
    programming("regresion-importes", "Corrige la regresión de unidades en factura y resumen. "
                "El origen entrega céntimos enteros. Ambos consumidores deben devolver euros Decimal exactos.",
                {"origen.py": "def importe(fila):\n    return fila['centimos']\n",
                 "factura.py": "from origen import importe\ndef factura(fila):\n    return importe(fila)\n",
                 "resumen.py": "from origen import importe\ndef resumen(filas):\n    return sum(importe(f) for f in filas)\n"},
                """from decimal import Decimal
from factura import factura
from origen import importe
from resumen import resumen
for n in (0, 19, -111, 201, 9007199254740993):
    fila = {'centimos': n}
    origen = importe(fila)
    assert type(origen) is int and origen == n, 'el origen debe seguir entregando céntimos enteros'
    v = factura(fila)
    assert isinstance(v, Decimal) and v == Decimal(n)/100
v = resumen([{'centimos': 9007199254740993}, {'centimos': -9007199254740992}])
assert isinstance(v, Decimal) and v == Decimal('0.01')
v = resumen([{'centimos':x} for x in (109, -10, 7)])
assert isinstance(v, Decimal) and v == Decimal('1.06')
assert isinstance(resumen([]), Decimal) and resumen([]) == 0
"""),
    programming("migrar-agenda", "Corrige cargar en agenda.py. Lee tanto la lista antigua de nombres "
                "como el objeto v2 con contactos. Devuelve registros con nombre, conserva orden, "
                "duplicados y campos adicionales de v2. Leer debe preservar el archivo.",
                {"agenda.py": "import json\nfrom pathlib import Path\ndef cargar(p):\n    return json.loads(Path(p).read_text())['contactos']\n"},
                """from agenda import cargar
import json
from pathlib import Path
p = Path('privada.json')
for raw, want in [([], []), (['Álex','Álex'], [{'nombre':'Álex'}]*2),
                  ({'version':2,'contactos':[{'nombre':'Bo','tel':'07'}]}, [{'nombre':'Bo','tel':'07'}])]:
    p.write_text(json.dumps(raw))
    before = p.read_bytes()
    assert cargar(p) == want and p.read_bytes() == before
"""),
    programming("reintentar-abono", "Corrige abonar(ruta, clave, importe) en caja.py. Al reintentar con la "
                "misma clave tras reiniciar debe contar una vez. Claves distintas se acumulan. Devuelve saldo.",
                {"caja.py": "from pathlib import Path\ndef abonar(ruta, clave, importe):\n    p=Path(ruta)\n    saldo=int(p.read_text()) if p.exists() else 0\n    p.write_text(str(saldo+importe))\n    return saldo+importe\n"},
                """import subprocess,sys
for key, delta, expected in [('a',7,7),('b',7,14),('a',7,14),('c',-2,12)]:
    code = f"from caja import abonar;print(abonar('saldo', {key!r}, {delta}))"
    assert subprocess.check_output([sys.executable,'-c',code],text=True).strip() == str(expected)
""", reserve=True),
    programming("limite-bloques", "Corrige bloques(datos,n) para entregar bloques de bytes sin perder el último. "
                "Entrada vacía produce cero bloques y n <= 0 debe lanzar ValueError.",
                {"bloques.py": "def bloques(datos,n):\n    for i in range(0,len(datos)-n+1,n):\n        yield datos[i:i+n]\n"},
                """from bloques import bloques
for n in (1,2,5,17):
    for size in range(23):
        data=bytes(range(size))
        assert list(bloques(data,n)) == [data[i:i+n] for i in range(0,size,n)]
for n in (-1,0):
    try: list(bloques(b'',n))
    except ValueError: pass
    else: raise AssertionError(n)
""", reserve=True),
]

PREVIOUS = """volumen-40 modo-oscuro volumen-en leer-config anadir-linea reinicio-denegado
editar-json dos-turnos sumar-csv tres-mayores py-primos py-arreglar-media varios-archivos
algoritmo-cambio web-dato-directo web-cita-fuente web-comparar web-contradiccion""".split()
