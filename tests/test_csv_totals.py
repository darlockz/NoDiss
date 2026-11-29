import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from nodiss import tools

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bench"))
from tasks_continuidad import CASES


class TestCsvTotals(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        self.ctx = tools.Context(tmp.name, self.work, [])
        self.table = self.work / "ventas.csv"

    def call(self, **args):
        return tools.REGISTRY["read_file"].run({"path": "ventas.csv", **args}, self.ctx)

    def test_missing_csv_path(self):
        with self.assertRaises(tools.ToolError) as error:
            self.call(sum_column="importe")
        self.assertEqual(str(error.exception),
                         f"no existe la ruta {str(self.table)!r}; comprueba el nombre y la carpeta")

    def test_directory_csv_path(self):
        self.table.mkdir()
        with self.assertRaises(tools.ToolError) as error:
            self.call(sum_column="importe")
        self.assertEqual(str(error.exception),
                         f"{str(self.table)!r} es un directorio; usa ls para listar su contenido")

    def test_missing_column_lists_available_columns(self):
        names = [f"campo_{i}" for i in range(31)]
        for header, available in (
            ('fecha;"pedido;id";importe', "'fecha', 'pedido;id', 'importe'"),
            ("\t".join(names), ", ".join(repr(name) for name in names[:30]) + ", ..."),
        ):
            with self.subTest(header=header):
                self.table.write_text(header + "\n", encoding="utf-8")
                with self.assertRaises(tools.ToolError) as error:
                    self.call(sum_column="precio")
                self.assertEqual(
                    str(error.exception),
                    "no se encontró la columna 'precio' en la cabecera"
                    f"; columnas disponibles: {available}",
                )

    def test_column_typo_suggests_closest_match(self):
        self.table.write_text("fecha,concepto,importe\n2026-10-01,pedido,120\n",
                              encoding="utf-8")
        with self.assertRaises(tools.ToolError) as error:
            self.call(sum_column="importes")
        self.assertTrue(str(error.exception).endswith("; ¿quisiste decir 'importe'?"))
        self.assertEqual(self.call(sum_column="importe")["total"], "120")

    def test_new_cases_and_independent_metrics(self):
        for case in CASES[:3]:
            case["setup"](self.work)
            original = self.table.read_bytes()
            args = {"path": "ventas.csv"}
            if case is not CASES[2]:
                args["sum_column"] = "importe"
            res = self.call(**{k:v for k,v in args.items() if k != "path"})
            call = dict(tool="read_file", args=args, result=json.dumps(res))
            r = SimpleNamespace(W=str(self.work), calls=[call], executed=[call],
                                final=res.get("total", "unidades, importe"))
            r.metrics = case["metrics"](r)
            self.assertTrue(case["check"](r)[0], r.metrics)
            self.assertEqual(original, self.table.read_bytes())
            if "sum_column" in args:
                r.executed = []
                self.assertTrue(case["metrics"](r)["answer_exact"])
                self.assertFalse(case["metrics"](r)["computed_output"])

    def test_malformed_values_and_headers(self):
        for text in ("a,a\n1,2", "b\n8", "a\nNaN", "a;b\n2", "a,b\n3,1\n,1",
                     'a,b\n"1,002",1', "a\n1e4"):
            self.table.write_text(text)
            with self.assertRaises(tools.ToolError, msg=text):
                self.call(sum_column="a")

    def test_whole_table(self):
        self.table.write_text('\ufeffcodigo;importe\n"a;b";0.10\n' + 'x;0.01\n'*1800)
        self.assertEqual(self.call(sum_column="importe")["total"], "18.10")
        with self.assertRaises(tools.ToolError):
            self.call(sum_column="importe", max_lines=1)
