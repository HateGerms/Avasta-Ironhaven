"""Prove del piano semplice e della lettura delle schede, con dati fittizi."""
import unittest

from check import ORDINE
import gear
import piano

ATTESE = """| Cosa | Dove | Quando |
|---|---|---|
| Fonte | Brak II | [ogni giro] verificare |
| Volt | Varrik | [ogni Pre-dawn] prima di dormire |
| Stazione | terrazza | [scade 2026-12-27_10] carica |
| Vecchia | — | nessun marcatore |

Testo fra le tabelle.

| Cosa | Chi | Quando |
|---|---|---|
| Console | — | [scade 2026-12-30_02] richiamo |
"""


class TestPiano(unittest.TestCase):
    def test_destinazioni(self):
        self.assertEqual(piano.destinazioni("2026-12-26_22"), ["2026-12-27_02", "2026-12-27_06"])
        self.assertEqual(piano.destinazioni("2026-12-27_06"), ["2026-12-27_10"])

    def test_scadenze(self):
        prima = piano.scadenze(["2026-12-27_02", "2026-12-27_06"], ATTESE)
        self.assertEqual([r.split("|")[1].strip() for r in prima], ["Fonte", "Volt"])
        dopo = piano.scadenze(["2026-12-27_10"], ATTESE)
        self.assertEqual([r.split("|")[1].strip() for r in dopo], ["Fonte", "Stazione"])

    def test_attese_vere_si_leggono(self):
        righe = list(piano.righe_attese((piano.RADICE / "attese.md").read_text(encoding="utf-8")))
        self.assertGreater(len(righe), 10)

    def test_segna_e_completo(self):
        testi = {n: [f"Do the work of {n}.", None] for n in ORDINE}
        p = piano.nuovo("2026-12-26_22", testi)
        for n in ORDINE:
            self.assertFalse(piano.completo(p))
            piano.segna(p, n, 1, f"Do the work of {n}.")
        self.assertTrue(piano.completo(p))

    def test_testo_diverso_non_si_spunta(self):
        p = piano.nuovo("2026-12-27_06", {n: ["Work."] for n in ORDINE})
        with self.assertRaises(ValueError):
            piano.segna(p, "Nyx", 1, "Other work.")

    def test_servono_tutti(self):
        with self.assertRaises(ValueError):
            piano.nuovo("2026-12-27_06", {"Nyx": ["Work."]})


def scheda(n, voci, scene=("Una scena",)):
    return dict(nome=n + " Cognome", salute="Healthy", luogo="Zone D", zona="Volcanic Mouth",
                prima="", seconda=None, voci=list(voci), scene=list(scene))


class TestGear(unittest.TestCase):
    def setUp(self):
        self.prima = {n: scheda(n, [f"voce {i}" for i in range(10)]) for n in ORDINE}

    def test_lettura_buona(self):
        att = {n: scheda(n, [f"voce {i}" for i in range(11)]) for n in ORDINE}
        errori, _ = gear.controlla(att, self.prima)
        self.assertEqual(errori, [])
        self.assertEqual(gear.differenze(self.prima, att)["Vera"], {"entrate": ["voce 10"], "uscite": []})

    def test_gear_crollato_blocca(self):
        att = dict(self.prima); att["Iris"] = scheda("Iris", ["voce 1", "voce 2", "voce 3"])
        errori, _ = gear.controlla(att, self.prima)
        self.assertTrue(any("Iris" in e and "rileggere" in e for e in errori))

    def test_scheda_sbagliata_blocca(self):
        att = dict(self.prima); att["Nyx"] = scheda("Gromm", ["voce"] * 10)
        errori, _ = gear.controlla(att)
        self.assertTrue(any("Nyx" in e for e in errori))

    def test_manca_un_personaggio(self):
        att = dict(self.prima); del att["Durin"]
        errori, _ = gear.controlla(att)
        self.assertTrue(errori)

    def test_spazi_non_contano(self):
        att = dict(self.prima); att["Vera"] = scheda("Vera", ["  voce   0"] + [f"voce {i}" for i in range(1, 10)])
        self.assertNotIn("Vera", gear.differenze(self.prima, att))


if __name__ == "__main__":
    unittest.main()
