#!/usr/bin/env python3
"""Test : une annonce dont le texte annonce une « surface cumulée » différente de la surface de la fiche est signalée, sans rien modifier."""
import os, sys, unittest, io, contextlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "generateur"))
with contextlib.redirect_stdout(io.StringIO()):
    import common

class TestSurface(unittest.TestCase):
    def annonce(self, surface, texte):
        return {"id": "t", "reference": "T1", "titre": "Immeuble", "surface": surface, "description_html": f"<p>{texte}</p>"}
    def test_ecart_signale(self):
        a = self.annonce(95.32, "Immeuble d’une surface cumulée de 123,32 m2, comprenant trois appartements et un local.")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(common.surface_ecart(a), (95.32, 123.32))
        self.assertEqual(a["surface"], 95.32)           # rien n'est écrasé
    def test_pas_d_ecart(self):
        self.assertIsNone(common.surface_ecart(self.annonce(60, "Surface cumulée de 60 m2.")))
    def test_sans_mention(self):
        self.assertIsNone(common.surface_ecart(self.annonce(60, "Bel appartement lumineux.")))
    def test_sans_surface(self):
        self.assertIsNone(common.surface_ecart(self.annonce(None, "Surface cumulée de 60 m2.")))
if __name__ == "__main__":
    unittest.main()
