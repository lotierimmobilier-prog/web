#!/usr/bin/env python3
"""Test : une location saisie en vente (référence « L », prix sous 1 000 €) est présentée en location, sans montant ; les autres annonces ne changent pas."""
import os, sys, unittest, io, contextlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "generateur"))
with contextlib.redirect_stdout(io.StringIO()):
    import common

class TestTransaction(unittest.TestCase):
    def test_location_saisie_en_vente(self):
        a = {"type": "vente", "prix": 847.0, "reference": "15_DLLCO170000913", "blocs": [{"titre": "Informations financières", "lignes": []}, {"titre": "Situation", "lignes": []}]}
        r = common.corriger_transaction(a)
        self.assertEqual((r["type"], r["prix"], [b["titre"] for b in r["blocs"]]), ("location", None, ["Situation"]))
        self.assertEqual((a["type"], a["prix"]), ("vente", 847.0))
    def test_inchangees(self):
        for a in ({"type": "vente", "prix": 3800.0, "reference": "2_BBVTE30000967"}, {"type": "vente", "prix": 135000.0, "reference": "2_BBLCO30000001"},
                  {"type": "location", "prix": 660.0, "reference": "2_BBLCO30000383"}, {"type": "vente", "prix": 500.0, "reference": None}):
            self.assertIs(common.corriger_transaction(a), a)

if __name__ == "__main__": unittest.main()
