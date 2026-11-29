import json
import os
from pathlib import Path
from unittest import mock

from nodiss.llm import LLMError, Reply, ToolCall
from nodiss.progress_log import ProgressLog
from test_agent import Base, Scripted, call


class TestProgressLog(Base):
    def setUp(self):
        super().setUp()
        env = mock.patch.dict(os.environ, {"NODISS_COMPACT_CONTEXT": "1"})
        env.start()
        self.addCleanup(env.stop)

    def test_console_excerpt_and_complete_archive(self):
        llm = Scripted(call("run_command", command="echo simulado"))
        agent = self.agent(llm)
        agent.progress.console_limit = 100
        agent.max_output = agent.ctx.max_output = 500
        stdout = "CABEZA\n" + "x" * 18000 + "\nCOLA\n"
        stderr = "aviso\n"
        with mock.patch("nodiss.tools.subprocess.Popen") as spawn:
            proc = spawn.return_value
            proc.communicate.return_value = (stdout, stderr)
            proc.returncode = 0
            agent.run("Consulta la salida.")
        messages = llm.calls[1]
        self.assertEqual([m["role"] for m in messages],
                         ["system", "user", "assistant", "tool"])
        result = json.loads(messages[-1]["content"])
        self.assertLessEqual(len(result["stdout"]) + len(result["stderr"]), 100)
        self.assertTrue(result["stdout"].startswith("CABEZA"))
        self.assertTrue(result["stdout"].endswith("COLA\n"))
        self.assertIn("[…]", result["stdout"])
        path = Path(result["archivo_salida"])
        self.assertEqual(json.loads(path.read_text()), {"stdout": stdout, "stderr": stderr})
        self.assertIn(str(path), messages[1]["content"])

    def test_run_code_failure_archives_full_streams(self):
        model = Scripted(call("run_code", command="python3 programa.py", cwd=self.work))
        agent = self.agent(model)
        stdout = "Inicio\n" + "x" * 8500
        stderr = "y" * 3600 + "\nValueError: prueba fallida"
        with mock.patch("nodiss.tools.sandbox_available", return_value=True), \
                mock.patch("nodiss.tools.sandbox_run", return_value=(1, stdout, stderr)):
            agent.run("Prueba el programa.")
        result = json.loads(model.calls[1][-1]["content"])
        self.assertEqual(result["exit_code"], 1)
        self.assertLessEqual(len(result["stdout"]) + len(result["stderr"]), 600)
        self.assertIn("fallo: ValueError: prueba fallida", model.calls[1][1]["content"])
        self.assertEqual(json.loads(Path(result["archivo_salida"]).read_text()),
                         {"stdout": stdout, "stderr": stderr})

    def test_failures_are_deduplicated_with_cause_and_file(self):
        log = ProgressLog(Path(self.tmp))
        args = {"path": "informe.md", "content": "nuevo"}
        for _ in range(2):
            log.record("write_file", args, '{"error": "Permiso denegado"}')
        log.record("write_file", {"path": "otro.md"}, '{"error": "Permiso denegado"}')
        log.record("write_file", args, '{"ok": true}')
        self.assertEqual(len(log.failures), 2)
        self.assertIn("write_file · archivo: informe.md · fallo: Permiso denegado",
                      log.failures.values())
        self.assertIn("write_file · archivo: informe.md · ok", log.steps)

    def test_compact_window_is_smaller_after_fifteen_turns_and_resets(self):
        transcripts = {}
        for mode in ("0", "1"):
            with mock.patch.dict(os.environ, {"NODISS_COMPACT_CONTEXT": mode}):
                model = Scripted(*(Reply(content=f"Respuesta {i}: " + "detalle " * 60)
                                   for i in range(16)))
                agent = self.agent(model)
                for i in range(16):
                    agent.run(f"Petición {i}: " + "información " * 20)
            transcripts[mode] = model.calls[-1]
        full, compact = transcripts["0"], transcripts["1"]
        self.assertEqual(len(full), 32)
        self.assertEqual(len(compact), 4)
        self.assertEqual(compact[0], full[0])
        self.assertEqual(compact[-2:], full[-2:])
        self.assertIn("Objetivo: Petición 0", compact[1]["content"])
        self.assertLess(len(json.dumps(compact)), len(json.dumps(full)))
        agent.reset()
        agent.run("Otra conversación")
        self.assertNotIn("Petición 0", json.dumps(model.calls[-1]))
        self.assertIn("Objetivo: Otra conversación", model.calls[-1][1]["content"])

    def test_opt_out_sends_unchanged_messages_and_creates_no_archive(self):
        calls = []
        command = call("run_command", command="echo simulado")
        for value in (None, "0"):
            with mock.patch.dict(os.environ):
                os.environ.pop("NODISS_COMPACT_CONTEXT", None)
                if value is not None:
                    os.environ["NODISS_COMPACT_CONTEXT"] = value
                model = Scripted(command)
                agent = self.agent(model)
            with mock.patch("nodiss.tools.subprocess.Popen") as spawn:
                proc = spawn.return_value
                proc.communicate.return_value = ("x" * 1000, "")
                proc.returncode = 0
                agent.run("Consulta la salida.")
            self.assertEqual(model.calls[1], agent.messages[:-1])
            self.assertEqual(json.loads(model.calls[1][-1]["content"])["stdout"], "x" * 1000)
            self.assertFalse((Path(self.tmp) / "data" / "console").exists())
            calls.append(model.calls)
        self.assertEqual(*calls)

    def test_multi_tool_batch_at_window_boundary_and_final_summary(self):
        model = Scripted(Reply(tool_calls=[
            ToolCall("a", "read_file", {"path": "a.txt"}),
            ToolCall("b", "read_file", {"path": "b.txt"}),
        ]), Reply(content="Resumen"))
        agent = self.agent(model)
        agent.max_steps = 1
        with mock.patch.object(agent, "execute", return_value='{"error": "No existe"}'):
            self.assertEqual(agent.run("Lee los archivos."), "Resumen")
        closing = model.calls[-1]
        self.assertEqual([m["role"] for m in closing], ["system", "user", "user", "user"])
        self.assertIn("archivo: a.txt · fallo: No existe", closing[1]["content"])
        self.assertIn("resultado_de_herramienta", closing[2]["content"])
        self.assertIn("Se agotaron los pasos", closing[3]["content"])

    def test_context_error_retries_with_less_history(self):
        def overflow(messages):
            raise LLMError("request exceeds the context")

        model = Scripted(Reply(content="Primera respuesta"),
                         overflow, Reply(content="Segunda respuesta"))
        agent = self.agent(model)
        agent.run("Objetivo inicial")
        self.assertEqual(agent.run("Siguiente petición"), "Segunda respuesta")
        self.assertEqual(len(model.calls[-2]), 4)
        self.assertEqual(len(model.calls[-1]), 3)
        self.assertIn("request exceeds the context", model.calls[-1][1]["content"])
