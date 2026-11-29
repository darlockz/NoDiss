"""Dictado: se prueba con un whisper-cli y un grabador de mentira (sin micrófono ni modelo)."""
import os
import stat
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from nodiss import config as config_mod
from nodiss import voice


def script(path: Path, body: str) -> str:
    path.write_text("#!/bin/sh\n" + body)
    path.chmod(path.stat().st_mode | stat.S_IEXEC)
    return str(path)


class TestVoice(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.model = self.dir / "ggml-small.bin"
        self.model.write_bytes(b"x")
        self.args = self.dir / "args.txt"
        self.bin = script(self.dir / "whisper-cli",
                          f'echo "$@" > {self.args}\nprintf " Abre la carpeta\\n de descargas. [BLANK_AUDIO]\\n"\n')
        self.cfg = {"bin": self.bin, "model": str(self.model)}

    def test_defaults_match_config(self):
        self.assertEqual(config_mod.DEFAULTS["voice"], voice.DEFAULTS)

    def test_find_reports_what_is_missing(self):
        with mock.patch.object(voice, "BIN_DIRS", ()), mock.patch.object(voice, "MODEL_DIRS", ()), \
                mock.patch("shutil.which", return_value=None), mock.patch.dict(os.environ, {"NODISS_VOZ_DIR": ""}):
            have = voice.find({})
        self.assertEqual(len(have["missing"]), 3)
        self.assertIn("whisper-cli", have["missing"][0])

    def test_find_uses_folder_from_environment(self):
        with mock.patch.dict(os.environ, {"NODISS_VOZ_DIR": str(self.dir)}), \
                mock.patch("shutil.which", side_effect=lambda n: None if n == "whisper-cli" else "/usr/bin/" + n):
            have = voice.find({})
        self.assertEqual(have["bin"], self.bin)
        self.assertEqual(have["model"], str(self.model))
        self.assertEqual(have["missing"], [])

    def test_transcribe_cleans_output_and_passes_language(self):
        text = voice.transcribe("/dev/null", {**self.cfg, "language": "es", "threads": 3})
        self.assertEqual(text, "Abre la carpeta de descargas.")
        args = self.args.read_text()
        self.assertIn("-l es", args)
        self.assertIn("-t 3", args)
        self.assertIn("--prompt", args)

    def test_transcribe_failure_is_a_voice_error(self):
        bad = script(self.dir / "malo", 'echo "no pude abrir el modelo" >&2\nexit 3\n')
        with self.assertRaises(voice.VoiceError) as e:
            voice.transcribe("/dev/null", {**self.cfg, "bin": bad})
        self.assertIn("no pude abrir el modelo", str(e.exception))

    def test_transcribe_without_model_says_what_is_missing(self):
        with mock.patch.object(voice, "MODEL_DIRS", ()), mock.patch.dict(os.environ, {"NODISS_VOZ_DIR": ""}):
            with self.assertRaises(voice.VoiceError) as e:
                voice.transcribe("/dev/null", {"bin": self.bin, "model": ""})
        self.assertIn("modelo de voz", str(e.exception))

    def test_phantom_phrases_from_silence_are_dropped(self):
        for t in (" ¡Suscríbete!", "Gracias por ver el video.", "Gracias.", " . ", "Subtítulos realizados por la comunidad de Amara.org"):
            self.assertEqual(voice.clean(t), "", t)
        self.assertEqual(voice.clean("Gracias por ayudarme con el disco."), "Gracias por ayudarme con el disco.")

    def test_voice_detector_is_used_and_not_taken_for_a_model(self):
        (self.dir / "ggml-silero-v6.2.0.bin").write_bytes(b"x")
        (self.dir / "ggml-medium-q5_0.bin").write_bytes(b"x")
        with mock.patch.dict(os.environ, {"NODISS_VOZ_DIR": str(self.dir)}):
            have = voice.find({"bin": self.bin})
            self.assertTrue(have["model"].endswith("ggml-medium-q5_0.bin"))      # el mejor, no silero
            self.assertTrue(have["vad"].endswith("ggml-silero-v6.2.0.bin"))
            voice.transcribe("/dev/null", {"bin": self.bin, "keep_last": False})
        self.assertIn("--vad -vm", self.args.read_text())

    def test_recorder_knows_when_the_mic_gives_sound(self):
        rec = voice.Recorder(self.cfg)
        rec.path = str(self.dir / "r.wav")
        Path(rec.path).write_bytes(b"\0" * 44 + b"\0" * 3000)
        self.assertFalse(rec.ready())                          # ceros: el Bluetooth aún no abrió el micrófono
        Path(rec.path).write_bytes(b"\0" * 44 + b"\0" * 3000 + b"\x10\x00")
        self.assertTrue(rec.ready())

    def test_clean_drops_silence_marks(self):
        self.assertEqual(voice.clean(" [BLANK_AUDIO] \n"), "")
        self.assertEqual(voice.clean("hola\n [Música] mundo"), "hola mundo")

    def _fake_recorder(self, body: str) -> str:
        return script(self.dir / "pw-record", body)

    def test_recorder_records_until_stop(self):
        # Escribe en el último argumento hasta que le llega la señal, como pw-record.
        rec_bin = self._fake_recorder(
            'for a; do f=$a; done\nhead -c 4000 /dev/urandom > "$f"\ntrap "exit 0" INT TERM\nwhile :; do sleep 0.05; done\n')
        with mock.patch("shutil.which", side_effect=lambda n: rec_bin if n == "pw-record" else None):
            rec = voice.Recorder(self.cfg)
            rec.start()
            self.assertTrue(rec.active)
            import time
            time.sleep(0.3)
            wav = rec.stop()
        self.assertTrue(Path(wav).is_file())
        rec.discard()
        self.assertFalse(Path(wav).exists())

    def test_empty_recording_is_an_error(self):
        rec_bin = self._fake_recorder("exit 0\n")
        with mock.patch("shutil.which", side_effect=lambda n: rec_bin if n == "pw-record" else None):
            rec = voice.Recorder(self.cfg)
            rec.start()
            rec.proc.wait()
            with self.assertRaises(voice.VoiceError):
                rec.stop()
        self.assertEqual(rec.path, "")

    def test_dictate_once_end_to_end(self):
        rec_bin = self._fake_recorder(
            'for a; do f=$a; done\nhead -c 4000 /dev/urandom > "$f"\ntrap "exit 0" INT TERM\nwhile :; do sleep 0.05; done\n')
        import time
        with mock.patch("shutil.which", side_effect=lambda n: rec_bin if n == "pw-record" else None):
            text = voice.dictate_once(self.cfg, wait=lambda: time.sleep(0.3))
        self.assertEqual(text, "Abre la carpeta de descargas.")


class TestSpeech(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.addCleanup(self.tmp.cleanup)
        self.said = self.dir / "dicho.txt"
        self.played = self.dir / "sonado.txt"
        # Piper de mentira: guarda lo que le llega y escribe un «wav» en el archivo de -f.
        self.piper = script(self.dir / "piper", f'cat > {self.said}\nwhile [ "$1" != "-f" ]; do shift; done\n'
                                                 'head -c 2000 /dev/zero > "$2"\n')
        self.player = script(self.dir / "pw-play", f'echo "$1" > {self.played}\nsleep 0.2\n')
        (self.dir / "voz.onnx").write_bytes(b"x")
        self.cfg = {"tts_bin": self.piper, "tts_voice": str(self.dir / "voz.onnx")}
        p = mock.patch("shutil.which", side_effect=lambda n: self.player if n == "pw-play" else None)
        p.start()
        self.addCleanup(p.stop)

    def test_speakable_strips_markup_code_and_links(self):
        text = "## Listo\n- El archivo **grande** es `foto.png`\n```\nls -la\n```\nMira https://example.org/x y [la guía](http://a.b)."
        out = voice.speakable(text)
        self.assertEqual(out, "Listo El archivo grande es foto.png (código) Mira (enlace) y la guía.")

    def test_speakable_cuts_long_answers_at_a_sentence(self):
        out = voice.speakable("Una frase corta. " * 100)
        self.assertLessEqual(len(out), voice.MAX_SPOKEN)
        self.assertTrue(out.endswith("."))

    def test_say_synthesizes_and_plays(self):
        sp = voice.Speaker(self.cfg)
        sp.say("Hola, **mundo**.", wait=True)
        self.assertEqual(self.said.read_text(), "Hola, mundo.")
        self.assertTrue(self.played.read_text().strip().endswith(".wav"))
        self.assertEqual(sp.wav, "")                                  # el temporal se borra

    def test_stop_silences(self):
        sp = voice.Speaker(self.cfg)
        sp.say("texto")
        self.assertTrue(sp.speaking)
        sp.stop()
        self.assertFalse(sp.speaking)

    def test_nothing_to_say_does_not_run_piper(self):
        voice.Speaker(self.cfg).say("```\nls\n```  https://example.org")
        self.assertFalse(self.said.exists())

    def test_missing_piper_is_reported(self):
        with self.assertRaises(voice.VoiceError) as e:
            voice.Speaker({**self.cfg, "tts_bin": "/no/existe"}).say("hola")
        self.assertIn("Piper", str(e.exception))

    def test_system_piper_is_never_used(self):
        # /usr/bin/piper en Debian es otro programa: no se busca en el PATH.
        with mock.patch.object(voice, "MODEL_DIRS", ()), mock.patch.dict(os.environ, {"NODISS_VOZ_DIR": ""}):
            self.assertEqual(voice.find_tts({})["bin"], voice.PIPER)


if __name__ == "__main__":
    unittest.main()
