"""Búsqueda en documentos, con vectores de mentira (sin modelo ni servidor)."""
import array
import math
import os
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

from nodiss import config as config_mod
from nodiss import docsearch as ds

WORDS = ["alquiler", "pollo", "seguro", "router", "perra", "viaje"]


class FakeEmbedder:
    """Un vector con una dimensión por palabra clave: basta para ordenar resultados."""
    started = 0

    def __init__(self, cfg=None):
        self.cfg = cfg

    def __enter__(self):
        FakeEmbedder.started += 1
        return self

    def __exit__(self, *a):
        pass

    def _vec(self, text):
        v = [float(text.lower().count(w)) for w in WORDS] + [0.01]
        n = math.sqrt(sum(x * x for x in v))
        return array.array("f", [x / n for x in v])

    def embed_docs(self, texts):
        return [self._vec(t) for t in texts]

    def embed_query(self, text):
        return self._vec(text)


class TestDocSearch(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.docs = self.root / "docs"
        (self.docs / "sub").mkdir(parents=True)
        self.db = self.root / "i.db"
        self.cfg = {"folders": [str(self.docs)], "model": str(self.root / "m.gguf")}
        (self.docs / "contrato.txt").write_text("Contrato de alquiler del piso. El alquiler se paga cada mes.")
        (self.docs / "sub" / "receta.md").write_text("Arroz con pollo: se sofríe el pollo con cebolla.")
        with zipfile.ZipFile(self.docs / "poliza.odt", "w") as z:
            z.writestr("content.xml", "<o><text:p>Póliza del seguro del carro.</text:p><text:p>Vence en marzo.</text:p></o>")
        (self.docs / "manual.html").write_text("<html><style>p{color:red}</style><p>Manual del router &amp; wifi</p></html>")
        (self.docs / ".oculto.txt").write_text("viaje secreto")
        (self.docs / "foto.jpg").write_bytes(b"\xff\xd8")
        FakeEmbedder.started = 0
        p = mock.patch.object(ds, "Embedder", FakeEmbedder)
        p.start()
        self.addCleanup(p.stop)

    def test_defaults_match_config(self):
        self.assertEqual(config_mod.DEFAULTS["docs"], ds.DEFAULTS)

    def test_extract_formats(self):
        self.assertIn("seguro del carro.\nVence", ds.extract(self.docs / "poliza.odt"))
        text = ds.extract(self.docs / "manual.html")
        self.assertIn("router & wifi", text)
        self.assertNotIn("color", text)
        self.assertEqual(ds.extract(self.docs / "foto.jpg"), "")

    def test_broken_document_is_skipped(self):
        (self.docs / "roto.docx").write_bytes(b"no es un zip")
        self.assertEqual(ds.extract(self.docs / "roto.docx"), "")
        st = ds.index(self.cfg, db=self.db)
        self.assertEqual(st["vacios"], 1)

    def test_chunks_cover_long_text_with_overlap(self):
        text = " ".join(f"Frase número {i} del documento." for i in range(200))
        parts = ds.chunks(text)
        self.assertGreater(len(parts), 3)
        self.assertTrue(all(len(p) <= ds.CHUNK for p in parts))
        self.assertIn("Frase número 0 ", parts[0])
        self.assertIn("Frase número 199 ", parts[-1])
        self.assertEqual(ds.chunks(""), [])
        self.assertEqual(ds.chunks("corto"), ["corto"])

    def test_scan_skips_hidden_and_other_types(self):
        names = sorted(p.name for p in ds.scan(self.cfg))
        self.assertEqual(names, ["contrato.txt", "manual.html", "poliza.odt", "receta.md"])

    def test_index_and_search(self):
        st = ds.index(self.cfg, db=self.db)
        self.assertEqual((st["documentos"], st["nuevos"]), (4, 4))
        hits = ds.search("cuánto es el alquiler", self.cfg, db=self.db)
        self.assertEqual(Path(hits[0]["path"]).name, "contrato.txt")
        self.assertEqual(Path(ds.search("receta de pollo", self.cfg, db=self.db)[0]["path"]).name, "receta.md")
        self.assertEqual(len({h["path"] for h in hits}), len(hits))      # un resultado por documento

    def test_index_is_incremental(self):
        ds.index(self.cfg, db=self.db)
        again = ds.index(self.cfg, db=self.db)
        self.assertEqual((again["nuevos"], again["quitados"]), (0, 0))
        self.assertEqual(FakeEmbedder.started, 1)                         # sin cambios no se arranca el modelo
        f = self.docs / "contrato.txt"
        f.write_text("Ahora habla del viaje a Lisboa, un viaje largo.")
        os.utime(f, (1, 1))
        (self.docs / "sub" / "receta.md").unlink()
        st = ds.index(self.cfg, db=self.db)
        self.assertEqual((st["nuevos"], st["quitados"]), (1, 1))
        self.assertEqual(Path(ds.search("viaje", self.cfg, db=self.db)[0]["path"]).name, "contrato.txt")
        self.assertNotIn("receta.md", [Path(h["path"]).name for h in ds.search("pollo", self.cfg, db=self.db)])
        self.assertEqual(ds.status(self.db)["documentos"], 3)

    def test_changing_model_rebuilds(self):
        ds.index(self.cfg, db=self.db)
        st = ds.index({**self.cfg, "model": str(self.root / "otro.gguf")}, db=self.db)
        self.assertEqual(st["nuevos"], 4)

    def test_empty_index_gives_no_results(self):
        self.assertEqual(ds.search("algo", self.cfg, db=self.db), [])

    def test_missing_model_is_reported(self):
        with mock.patch.object(ds, "MODEL_DIRS", ()), mock.patch.dict(os.environ, {"NODISS_BUSQUEDA_DIR": ""}):
            have = ds.find({"model": "", "server": "/no/existe"})
        self.assertEqual(len(have["missing"]), 2)


if __name__ == "__main__":
    unittest.main()
