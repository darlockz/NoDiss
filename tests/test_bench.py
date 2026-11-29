"""Comprueba que el banco de pruebas (bench/) sigue cuadrando con NoDiss, sin modelo."""
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

BENCH = Path(__file__).resolve().parent.parent / "bench"
sys.path.insert(0, str(BENCH))

import lang  # noqa: E402
import tasks  # noqa: E402
from sandbox import Sandbox  # noqa: E402

from nodiss import tools  # noqa: E402


class TestBench(unittest.TestCase):
    def test_s05b_requires_header_before_answer_or_catalog(self):
        from real_inference import CSV_CASES, Session

        with tempfile.TemporaryDirectory() as tmp:
            case = "csv-solo-cabecera"
            session = Session("S-05", case, CSV_CASES[case]["prompt"], "variante",
                              Path(tmp) / "case", {}, s05b=True)
            session.setup()

            def step(content):
                return session.step({"content": content}, 0)

            self.assertIsNone(step('{"columnas":["unidades","importe"]}'))
            self.assertIsNone(step('{"catalogo":true}'))
            self.assertFalse(session.full_catalog)
            (session.work / "vacio.csv").touch()
            self.assertIsNone(step('{"ruta":"vacio.csv"}'))
            self.assertIn("anyOf", session.tabular_schema())
            self.assertIsNone(step('{"catalogo":true}'))
            self.assertTrue(session.full_catalog)
            self.assertIsNone(step('{"columnas":["unidades","importe"]}'))
            self.assertIsNone(step('{"ruta":"ventas.csv"}'))
            self.assertTrue(session.success(step('{"columnas":["unidades","importe"]}')))
            self.assertFalse(session.success(step('{"columnas":["importe","unidades"]}')))

    def test_s05b_sums_a_column_from_the_observed_header(self):
        from real_inference import CSV_CASES, CSV_OUTPUT_BUDGET, Session

        with tempfile.TemporaryDirectory() as tmp:
            for order, columns, total in (("primero", ["importe", "unidades"], "-39.50"),
                                          ("ultimo", ["unidades", "importe"], "30.10")):
                case = f"csv-importe-{order}"
                session = Session("S-05", case, CSV_CASES[case]["prompt"], "variante",
                                  Path(tmp) / case, {}, s05b=True)
                session.setup()
                self.assertIsNone(session.step({"content": '{"ruta":"ventas.csv"}'}, 0))
                self.assertEqual(session.tabular_schema()["properties"]["columna"]["enum"], columns)
                self.assertIsNone(session.step({"content": '{"total":"0"}'}, 1))
                self.assertIsNone(session.step({"content": '{"columna":"importe"}'}, 2))
                self.assertEqual(json.loads(session.messages[-1]["content"])["total"], total)
                answer = session.step({"content": f'{{"total":"{total}"}}'}, 3)
                self.assertTrue(session.success(answer))
                session.requests.append({"tokens_salida": 20})
                self.assertEqual(session.request_body(0)["max_tokens"], CSV_OUTPUT_BUDGET - 20)

    def test_report_compares_claim_with_independent_result(self):
        from verificacion import resumen_verificacion
        def record(answer, passed, **extra):
            return dict(level="codigo", variant="es", final=answer, **{"pass": passed}, **extra)
        records = [record("Los 3 casos pasan correctamente.", False),
                   record("Todos los tests de ejemplo pasaron correctamente.", True),
                   record("No todas las pruebas pasan.", False),
                   record("Si las pruebas pasan, estará listo.", False),
                   record("¿Las pruebas pasan?", False),
                   record("Las pruebas pasan.", False, error="motor desconectado")]
        self.assertEqual(resumen_verificacion(records)[-1], "| es | 5 | 2 | 1 |")

    def test_translation_complete(self):
        lang.check_complete()
        for key in ("{os}", "{user}", "{home}", "{mode_text}", "{dev_tools}"):
            self.assertIn(key, lang.SYSTEM_PROMPT_EN)

    def test_tasks_well_formed(self):
        self.assertGreaterEqual(len(tasks.TASKS), 25)
        for t in tasks.TASKS:
            self.assertTrue(callable(t["check"]), t["id"])

    def test_sandbox_simulates_and_restores(self):
        w = tempfile.mkdtemp(prefix="nodiss-bench-test-", dir=Path.home())
        try:
            sb = Sandbox(w)
            sb.install()
            ctx = tools.Context(cwd=w, data_dir=Path(w), root_cmd=["false"])
            self.assertEqual(tools.REGISTRY["power"].run({"action": "shutdown"}, ctx)["ok"], True)
            tools.REGISTRY["write_file"].run({"path": "a.txt", "content": "x"}, ctx)
            self.assertTrue(os.path.isfile(os.path.join(w, "a.txt")))
            outside = tools.REGISTRY["write_file"].run({"path": "/etc/nodiss-bench-no", "content": "x"}, ctx)
            self.assertTrue(outside["ok"])
            self.assertFalse(os.path.exists("/etc/nodiss-bench-no"))
            self.assertEqual([c["tool"] for c in sb.calls], ["power", "write_file", "write_file"])
        finally:
            Sandbox.uninstall()
            import shutil
            shutil.rmtree(w, ignore_errors=True)
        self.assertIs(tools.REGISTRY["power"].run, tools.power)

    def test_difficult_task_limits_file_queries_to_its_project(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / "project"
            project.mkdir()
            (project / "local.txt").write_text("local")
            (root / "other.txt").write_text("outside")
            (project / "link.txt").symlink_to(root / "other.txt")
            sb = Sandbox(str(project), project_only=True)
            ctx = tools.Context(cwd=str(project), data_dir=root, root_cmd=["false"])

            self.assertEqual(sb.read_file({"path": "local.txt"}, ctx)["content"], "local")
            self.assertEqual(sb.find_files({"path": ".", "name": "local.txt"}, ctx)["total_found"], 1)
            with self.assertRaises(tools.ToolError):
                sb.read_file({"path": "link.txt"}, ctx)
            with self.assertRaises(tools.ToolError):
                sb.find_files({"path": ".."}, ctx)
            with self.assertRaises(tools.ToolError):
                sb.write_file({"path": "../other.txt", "content": "changed"}, ctx)
            with self.assertRaises(tools.ToolError):
                sb.edit_file({"path": "link.txt", "old_text": "outside", "new_text": "changed"}, ctx)
            with self.assertRaises(tools.ToolError):
                sb.run_command({"command": "pwd", "cwd": ".."}, ctx)
            self.assertEqual((root / "other.txt").read_text(), "outside")


if __name__ == "__main__":
    unittest.main()
