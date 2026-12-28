"""Prove del piano semplice e della lettura delle schede, con dati fittizi."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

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

    # --- la spunta vale solo con ciò che dice il sito, e solo per quel testo (28 dicembre 2026) ---

    def tutti(self, turno="2026-12-27_06", caselle=1):
        return piano.nuovo(turno, {n: [f"Do the work of {n}."] + [None] * (caselle - 1) for n in ORDINE})

    def test_un_piano_senza_ordini_non_nasce_e_non_e_completo(self):
        with self.assertRaisesRegex(ValueError, "prima casella"):
            piano.nuovo("2026-12-27_06", {n: [None] for n in ORDINE})
        vuoto = dict(turno="2026-12-27_06", destinazioni=["2026-12-27_10"], testi={n: [None] for n in ORDINE}, riletti={n: [] for n in ORDINE})
        self.assertFalse(piano.completo(vuoto))
        self.assertEqual(len(piano.manca(vuoto)), len(ORDINE))

    def test_la_spunta_vuole_cio_che_dice_il_sito(self):
        p = self.tutti()
        with self.assertRaisesRegex(ValueError, "uno dei due"):
            piano.segna(p, "Nyx", 1)
        with self.assertRaises(ValueError):
            piano.segna(p, "Nyx", 1, impronta_letta=piano.impronta("Do the work of Nyx!"))
        piano.segna(p, "Nyx", 1, impronta_letta=piano.impronta("Do the work of Nyx."))
        self.assertEqual(p["riletti"]["Nyx"], [1])

    def test_da_terminale_non_si_spunta_senza_impronta(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.json"
            f.write_text(json.dumps(self.tutti()), encoding="utf-8")
            giro = lambda *a: subprocess.run([sys.executable, str(Path(piano.__file__)), *a], capture_output=True, text=True)
            self.assertNotEqual(giro("segna", str(f), "Nyx", "1").returncode, 0)
            self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["riletti"]["Nyx"], [])
            lette = json.dumps({n: [piano.impronta(f"Do the work of {n}."), None] for n in ORDINE})
            fatto = giro("segna-tutti", str(f), json.dumps(lette))  # scritto due volte, come lo rende il browser
            self.assertEqual((fatto.returncode, fatto.stdout.strip()), (0, "completo"))

    def test_un_testo_cambiato_torna_da_rileggere(self):
        p = self.tutti()
        self.assertEqual(piano.segna_tutti(p, {n: [piano.impronta(f"Do the work of {n}.")] for n in ORDINE}), [])
        self.assertTrue(piano.completo(p))
        p["testi"]["Nyx"][0] = "Do something else."
        self.assertEqual(piano.manca(p), ["Nyx casella 1: il testo è cambiato dopo la rilettura"])
        p = self.tutti()
        piano.segna_tutti(p, {n: [piano.impronta(f"Do the work of {n}.")] for n in ORDINE})
        piano.correggi(p, "Iris", 1, "Rifle the barrel.", "Davide: prima la canna", "2026-12-28T19:00Z")
        self.assertEqual(p["correzioni"][0]["prima"], {"Iris": "Do the work of Iris."})
        self.assertEqual(piano.manca(p), ["Iris casella 1: da rileggere dal sito"])

    def test_segna_tutti_dice_cio_che_non_torna(self):
        p = self.tutti()
        lette = {n: [piano.impronta(f"Do the work of {n}."), None] for n in ORDINE}
        lette["Vera"], lette["Durin"] = [None, None], [piano.impronta("Another text."), None]
        guai = piano.segna_tutti(p, lette)
        self.assertEqual(len(guai), 2)
        self.assertIn("Vera casella 1: sul sito è vuota", guai)
        self.assertFalse(piano.completo(p))
        self.assertEqual(len([n for n in ORDINE if p["riletti"][n]]), len(ORDINE) - 2)

    def test_dopo_il_predawn_la_prima_casella_del_sito_e_il_morning(self):
        p = piano.nuovo("2026-12-26_22", {n: [f"Sleep, {n}.", f"Morning work of {n}."] for n in ORDINE})
        self.assertEqual(piano.segna_tutti(p, {n: [piano.impronta(f"Sleep, {n}."), piano.impronta(f"Morning work of {n}.")] for n in ORDINE}), [])
        piano.correggi(p, "Julia", 2, "Run the brine cells.", "Davide", "2026-12-27T03:48Z")
        dopo = {n: [piano.impronta(p["testi"][n][1]), None] for n in ORDINE}
        self.assertEqual(piano.segna_tutti(p, dopo, dopo="2026-12-27_02"), [])
        self.assertTrue(piano.completo(p))

    def test_dal_terminale_le_scadenze_tengono_il_da_farsi(self):
        riga = "| **Aron** " + "storia " * 80 + "<!--aron-->Da far nominare · Stamp mill.<!--/aron--> | Ironhaven | [ogni Noon] Service a tre macchine |"
        corta = piano.per_il_terminale(riga)
        self.assertLess(len(corta), 320)
        for pezzo in ("**Aron**", "Da far nominare · Stamp mill.", "Ironhaven", "[ogni Noon] Service a tre macchine"):
            self.assertIn(pezzo, corta)
        self.assertEqual(piano.per_il_terminale("| Fonte | Brak II | [ogni giro] verificare |"), "Fonte | Brak II | [ogni giro] verificare")


def scheda(n, voci, scene=("Una scena",), **altro):
    return {**dict(nome=n + " Cognome", salute="Healthy", luogo="Zone D", zona="Volcanic Mouth",
                   prima="", seconda=None, voci=list(voci), scene=list(scene)), **altro}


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

    # --- la lettura dev'essere quella del turno appena risolto, e completa (28 dicembre 2026) ---

    def test_il_turno_si_riconosce_da_come_lo_scrive_il_sito(self):
        self.assertEqual(gear.etichetta("2026-12-28_02"), "Dec 28, 2026 · Pre-dawn")
        self.assertTrue(gear.stesso_turno("Dec 28, 2026 · Pre-dawn", "2026-12-28_02"))
        self.assertTrue(gear.stesso_turno("Jan 05, 2027 · Noon", "2027-01-05_10"))
        self.assertFalse(gear.stesso_turno("Dec 28, 2026 · Afternoon", "2026-12-28_10"))
        self.assertFalse(gear.stesso_turno(None, "2026-12-28_10"))

    def test_la_scheda_di_un_altro_turno_o_in_calcolo_blocca(self):
        buona = {n: scheda(n, ["voce"] * 10, turno="Dec 28, 2026 · Evening", inCalcolo=False) for n in ORDINE}
        self.assertEqual(gear.controlla(buona, turno="2026-12-28_18"), ([], []))
        self.assertEqual(len(gear.controlla(buona, turno="2026-12-28_22")[0]), len(ORDINE))
        buona["Gromm"]["inCalcolo"] = True
        buona["Iris"]["salute"] = ""
        errori, _ = gear.controlla(buona, turno="2026-12-28_18")
        self.assertEqual(sorted(e.split(":")[0] for e in errori), ["Gromm", "Iris"])

    def test_senza_cronache_il_turno_non_e_stato_calcolato(self):
        vuote = {n: scheda(n, ["voce"] * 10, scene=()) for n in ORDINE}
        errori, avvisi = gear.controlla(vuote)
        self.assertEqual((len(errori), avvisi), (1, []))
        vuote["Vera"]["scene"] = ["Una scena"]
        errori, avvisi = gear.controlla(vuote)
        self.assertEqual((errori, len(avvisi)), ([], len(ORDINE) - 1))


class TestLetturaLeggera(unittest.TestCase):
    """Dalla pagina arriva solo ciò che manca; il resto viene dal turno prima e dai piani, e deve tornare uguale."""

    ORDINI = {n: f"Do the work of {n}, then tell Kacia Binva aloud how many." for n in ORDINE}

    def lettura(self, voci=10, prima=None, turno="Dec 28, 2026 · Evening"):
        return {n: scheda(n, [f"voce {i}" for i in range(voci)], prima=prima and prima[n], inCalcolo=False, turno=turno,
                          intestazione=f"{turno}\n\n{n} Cognome has entered evening phase with the instructions {self.ORDINI[n]}\n\n12m ago")
                for n in ORDINE}

    def setUp(self):
        self.base = self.lettura()
        self.per_la_pagina = {"_base": "2026-12-28_14", **{n: v[:3] for n, v in gear.impronte(self.base).items()}}
        self.testi = [(t, False) for t in self.ORDINI.values()] + [("Sleep until dawn.", False)]

    def giro(self, vera, testi=None):
        leggera = json.loads(json.dumps(gear.compatta(vera, self.per_la_pagina)))  # come arriva dal browser
        return leggera, gear.ricomponi(leggera, self.base, self.testi if testi is None else testi)

    def test_torna_la_lettura_intera(self):
        vera = self.lettura(prima={n: "Sleep until dawn." for n in ORDINE})
        vera["Iris"]["voci"].append("bored barrel")
        vera["Nyx"]["prima"] = ""
        leggera, (letture, guai, avvisi) = self.giro(vera)
        self.assertEqual((guai, avvisi), ([], []))
        self.assertEqual(letture, vera)
        self.assertEqual([n for n in ORDINE if "voci" in leggera[n]], ["Iris"])
        self.assertNotIn("Sleep until dawn.", json.dumps(leggera))
        self.assertEqual(list(letture["Vera"]), list(gear.ORDINE_CAMPI))

    def test_un_ordine_che_non_e_nei_piani_si_dice(self):
        vera = self.lettura()
        _, (letture, guai, _) = self.giro(vera, [(t, False) for n, t in self.ORDINI.items() if n != "Durin"])
        self.assertEqual(len(guai), 1)
        self.assertIn("Durin: l'ordine girato sul sito non è in nessun piano", guai[0])
        leggera = gear.compatta(vera, self.per_la_pagina)
        leggera["Durin"]["intestazione"] = vera["Durin"]["intestazione"]  # il testo intero, preso dalla pagina
        letture, guai, _ = gear.ricomponi(leggera, self.base, [(t, False) for n, t in self.ORDINI.items() if n != "Durin"])
        self.assertEqual((guai, letture), ([], vera))

    def test_il_testo_di_prima_di_una_correzione_e_un_avviso(self):
        vera = self.lettura()
        testi = [(t, n == "Julia") for n, t in self.ORDINI.items()]
        _, (letture, guai, avvisi) = self.giro(vera, testi)
        self.assertEqual((guai, len(avvisi)), ([], 1))
        self.assertIn("Julia", avvisi[0])

    def test_un_gear_che_non_torna_e_una_scheda_letta_male_si_dicono(self):
        vera = self.lettura()
        leggera = gear.compatta(vera, self.per_la_pagina)
        leggera["Gromm"]["g"] = [10, 1, 2]
        leggera["Vera"] = {"nome": "Vera", "errore": "pagina sbagliata"}
        _, guai, _ = gear.ricomponi(leggera, self.base, self.testi)
        self.assertEqual(sorted(g.split(":")[0] for g in guai), ["Gromm", "Vera"])

    def test_le_letture_vere_si_ricompongono(self):
        turni = sorted(f.stem for f in (gear.RADICE / "letture").glob("2026-12-28_*.json"))[:4]
        for prima, turno in zip(turni, turni[1:]):
            base, vera = gear.carica(prima), gear.carica(turno)
            leggera = gear.compatta(vera, {"_base": prima, **{n: v[:3] for n, v in gear.impronte(base).items()}})
            letture, guai, _ = gear.ricomponi(json.loads(json.dumps(leggera)), base, gear.testi_dei_piani(turno))
            self.assertEqual(guai, [], turno)
            self.assertEqual(letture, vera, turno)
            self.assertLess(len(json.dumps(leggera)), 0.7 * len(json.dumps(vera)), turno)

    def test_il_programma_del_sito_si_riattiva_solo_se_e_quello_del_repo(self):
        import hashlib
        p = gear.programma_del_sito()
        intero = (gear.RADICE / "strumenti" / "sito.js").read_text(encoding="utf-8")
        self.assertLess(len(p), len(intero))
        self.assertFalse([r for r in p.splitlines() if not r.strip() or r.lstrip().startswith("//")])
        for nome in ("__L", "__scrivi", "__scrivi2", "__correggi", "__correggi2", "__server", "__leggiTutti", "__compatta", "__serverImpronte"):
            self.assertIn(f"window.{nome} = ", p)
        atteso = hashlib.sha256(("(function () {\n" + p + "\n})();").encode("utf-8")).hexdigest()
        self.assertEqual(gear.impronta_del_sito(), atteso)
        riga, tutto = gear.riga_del_sito(), gear.sito_intero()
        self.assertLess(len(riga), 700)
        for testo in (riga, tutto):
            self.assertIn(atteso, testo)
            self.assertIn(gear.CHIAVE_SITO, testo)
            self.assertNotIn("eval(", testo)
        self.assertTrue(tutto.startswith("window.__sito = function () {\n" + p + "\n};\n"))

    def test_se_sito_js_cambia_cambia_l_impronta(self):
        vera = gear.RADICE
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "strumenti").mkdir()
            testo = (vera / "strumenti" / "sito.js").read_text(encoding="utf-8")
            try:
                gear.RADICE = Path(d)
                (Path(d) / "strumenti" / "sito.js").write_text(testo, encoding="utf-8")
                prima = gear.impronta_del_sito()
                (Path(d) / "strumenti" / "sito.js").write_text(testo.replace("'Save'", "'Salva'"), encoding="utf-8")
                dopo = gear.impronta_del_sito()
                (Path(d) / "strumenti" / "sito.js").write_text("// un commento in più\n" + testo, encoding="utf-8")
                col_commento = gear.impronta_del_sito()
            finally:
                gear.RADICE = vera
        self.assertNotEqual(prima, dopo)
        self.assertEqual(prima, col_commento)  # i commenti non entrano nella pagina

    def test_pagina_e_workspace_fanno_lo_stesso_conto(self):
        js = (gear.RADICE / "strumenti" / "sito.js").read_text(encoding="utf-8")
        for pezzo in ("window.__compatta", "window.__serverImpronte", "window.__imp", "window.__testa", f"const FRASE = '{gear.FRASE}'"):
            self.assertIn(pezzo, js)


if __name__ == "__main__":
    unittest.main()
