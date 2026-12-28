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
        testi = {n: [f"Do the work of {n}."] for n in ORDINE}
        p = piano.nuovo("2026-12-27_06", testi)
        for n in ORDINE:
            self.assertFalse(piano.completo(p))
            piano.segna(p, n, 1, f"Do the work of {n}.")
        self.assertTrue(piano.completo(p))

    def test_alla_midnight_servono_tutte_e_due_le_caselle(self):
        p = piano.nuovo("2026-12-26_22", {n: [f"Sleep, {n}.", None] for n in ORDINE})
        for n in ORDINE:
            piano.segna(p, n, 1, f"Sleep, {n}.")
        self.assertEqual(piano.manca(p)[0], "Vera: manca l'ordine della casella 2 (Morning)")
        self.assertEqual(len(piano.manca(p)), len(ORDINE))
        for n in ORDINE:
            p["testi"][n][1] = f"Morning work of {n}."
            piano.segna(p, n, 2, f"Morning work of {n}.")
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

    # --- dopo il secondo controllo di ChatGPT, 28 dicembre 2026 ---

    def test_una_casella_smentita_dal_server_perde_la_spunta(self):
        p = piano.nuovo("2026-12-26_22", {n: [f"Sleep, {n}.", f"Morning work of {n}."] for n in ORDINE})
        tutte = {n: [piano.impronta(f"Sleep, {n}."), piano.impronta(f"Morning work of {n}.")] for n in ORDINE}
        self.assertEqual(piano.segna_tutti(p, tutte), [])
        self.assertTrue(piano.completo(p))
        al_predawn = {n: [piano.impronta(f"Morning work of {n}."), None] for n in ORDINE}
        al_predawn["Nyx"] = [None, None]                      # il server dà vuota la casella del Morning di Nyx
        al_predawn["Iris"] = [piano.impronta("Something else."), None]
        guai = piano.segna_tutti(p, al_predawn, dopo="2026-12-27_02")
        self.assertEqual(sorted(g.split(":")[0] for g in guai), ["Iris casella 2", "Nyx casella 2"])
        self.assertEqual(piano.manca(p, dopo="2026-12-27_02"), ["Nyx casella 2: da rileggere dal sito", "Iris casella 2: da rileggere dal sito"])
        self.assertFalse(piano.completo(p))

    def test_dopo_un_turno_gia_girato_non_si_rilegge_piu(self):
        p = piano.nuovo("2026-12-26_22", {n: [f"Sleep, {n}.", f"Morning work of {n}."] for n in ORDINE})
        al_predawn = {n: [piano.impronta(f"Morning work of {n}."), None] for n in ORDINE}
        self.assertEqual(piano.segna_tutti(p, al_predawn, dopo="2026-12-27_02"), [])
        self.assertEqual(len(piano.manca(p)), len(ORDINE))            # le prime caselle non sono mai state rilette
        self.assertEqual(piano.manca(p, dopo="2026-12-27_02"), [])   # ma ormai sono girate: conta ciò che è sul sito

    def test_dopo_sbagliato_o_caselle_in_piu_si_dicono(self):
        p = piano.nuovo("2026-12-26_22", {n: [f"Sleep, {n}.", f"Morning work of {n}."] for n in ORDINE})
        piano.segna_tutti(p, {n: [piano.impronta(f"Sleep, {n}."), piano.impronta(f"Morning work of {n}.")] for n in ORDINE})
        with self.assertRaisesRegex(ValueError, "Nessuna casella"):
            piano.segna_tutti(p, {}, dopo="2026-12-27_06")
        with self.assertRaisesRegex(ValueError, "--dopo vuole un turno"):
            piano.segna_tutti(p, {}, dopo="domani")
        al_predawn = {n: [piano.impronta(f"Morning work of {n}."), None] for n in ORDINE}
        al_predawn["Gromm"][1] = piano.impronta("An unexpected text.")
        self.assertEqual(piano.segna_tutti(p, al_predawn, dopo="2026-12-27_02"), ["Gromm: sul sito c'è una casella in più, che questo piano non prevede"])
        del al_predawn["Durin"]
        self.assertIn("Durin: il server non l'ha riletto", piano.segna_tutti(p, al_predawn, dopo="2026-12-27_02"))

    def test_un_piano_di_prima_prende_l_impronta_alla_prima_rilettura(self):
        vecchio = dict(turno="2026-12-27_06", destinazioni=["2026-12-27_10"], testi={n: [f"Do the work of {n}."] for n in ORDINE},
                       riletti={n: [1] for n in ORDINE})  # spuntato col metodo di prima, senza impronte
        self.assertTrue(piano.completo(vecchio))
        piano.segna(vecchio, "Nyx", 1, "Do the work of Nyx.")
        self.assertEqual(vecchio["verificati"], {"Nyx": {"1": piano.impronta("Do the work of Nyx.")}})
        self.assertTrue(piano.completo(vecchio))               # le altre spunte restano quelle di prima, non certificate a posteriori
        vecchio["testi"]["Nyx"][0] = "Do something else."
        self.assertEqual(piano.manca(vecchio), ["Nyx casella 1: il testo è cambiato dopo la rilettura"])

    def test_nuovo_non_sovrascrive_un_piano_gia_salvato(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "piani").mkdir()
            testi = {n: [f"Do the work of {n}."] for n in ORDINE}
            salvato = piano.salva_nuovo("2026-12-27_06", testi, radice=d)
            p = json.loads(salvato.read_text(encoding="utf-8")); p["riletti"]["Vera"] = [1]; salvato.write_text(json.dumps(p), encoding="utf-8")
            with self.assertRaisesRegex(FileExistsError, "esiste già"):
                piano.salva_nuovo("2026-12-27_06", testi, radice=d)
            self.assertEqual(json.loads(salvato.read_text(encoding="utf-8"))["riletti"]["Vera"], [1])
            piano.salva_nuovo("2026-12-27_06", testi, sostituisci=True, radice=d)
            self.assertEqual(json.loads(salvato.read_text(encoding="utf-8"))["riletti"]["Vera"], [])

    def test_le_scadenze_prendono_anche_le_righe_che_nominano_questo_giro(self):
        attese = ATTESE + """
| Cosa | Chi | Quando |
|---|---|---|
| Ibisco | Kacia | [scade 2026-12-29_18] Midnight del 28: la chiede Vera. Al giro delle 22:35: se i fasci sono a bagno |
| Macchine | Aron | [scade 2026-12-30_14] al giro delle 22:35 quali ha fatto |
| Mulino | Durin | [scade 2026-12-30_14] Pre-dawn del 29: riposo. Poi le sfere |
| Lontana | — | [scade 2026-12-30_14] Midnight del 280 e giro delle 06:35 |
"""
        nomi = lambda dest: [r.split("|")[1].strip() for r in piano.scadenze(dest, attese)]
        self.assertEqual(nomi(["2026-12-29_02", "2026-12-29_06"]), ["Fonte", "Volt", "Stazione", "Ibisco", "Macchine", "Mulino"])
        self.assertEqual(nomi(["2026-12-28_22"]), ["Fonte", "Stazione", "Ibisco"])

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

    def test_una_scheda_senza_turno_non_passa_quando_il_turno_e_atteso(self):
        buona = {n: scheda(n, ["voce"] * 10, turno="Dec 28, 2026 · Evening", inCalcolo=False) for n in ORDINE}
        buona["Nyx"]["turno"] = None
        del buona["Durin"]["turno"]
        buona["Vera"]["inCalcolo"] = None
        errori, avvisi = gear.controlla(buona, turno="2026-12-28_18")
        self.assertEqual(sorted(e.split(":")[0] for e in errori), ["Durin", "Nyx"])
        self.assertEqual(avvisi, ["Vera: stato del calcolo non letto dalla scheda"])
        self.assertEqual(gear.controlla(buona), ([], []))  # senza turno atteso resta il controllo di prima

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

    def test_un_ordine_fuori_posto_si_dice(self):
        vera = self.lettura()
        vera["Vera"]["intestazione"] = vera["Vera"]["intestazione"].replace(self.ORDINI["Vera"], self.ORDINI["Nyx"])
        del_turno = [dict(testo=t, chi=n, turno="2026-12-28_18", vecchio=False) for n, t in self.ORDINI.items()]
        leggera = json.loads(json.dumps(gear.compatta(vera, self.per_la_pagina)))
        letture, guai, avvisi = gear.ricomponi(leggera, self.base, del_turno, "2026-12-28_18")
        self.assertEqual((guai, avvisi), ([], ["Vera: l'ordine girato sul sito è l'ordine scritto per Nyx"]))
        self.assertEqual(letture, vera)  # la lettura dice ciò che il sito mostra; l'avviso dice che non è ciò che si voleva
        buona = json.loads(json.dumps(gear.compatta(self.lettura(), self.per_la_pagina)))
        self.assertEqual(gear.ricomponi(buona, self.base, del_turno, "2026-12-28_18")[1:], ([], []))
        _, guai, avvisi = gear.ricomponi(buona, self.base, del_turno, "2026-12-28_22")
        self.assertEqual((guai, len(avvisi)), ([], len(ORDINE)))
        self.assertIn("è un suo ordine, ma scritto per 2026-12-28_18", avvisi[0])

    def test_un_testo_messo_a_mano_deve_tornare_con_la_pagina(self):
        vera = self.lettura(prima={n: "A text Davide wrote by hand." for n in ORDINE})
        leggera = json.loads(json.dumps(gear.compatta(vera, self.per_la_pagina)))
        _, guai, _ = gear.ricomponi(leggera, self.base, self.testi)
        self.assertEqual(len(guai), len(ORDINE))
        for n in ORDINE:
            leggera[n]["prima"] = vera[n]["prima"]
        letture, guai, avvisi = gear.ricomponi(leggera, self.base, self.testi)
        self.assertEqual((guai, letture, len(avvisi)), ([], vera, len(ORDINE)))
        leggera["Iris"]["prima"] = "Another text."
        self.assertEqual([g.split(":")[0] for g in gear.ricomponi(leggera, self.base, self.testi)[1]], ["Iris"])

    def test_al_cambio_del_mese_i_piani_di_prima_si_trovano(self):
        vera = gear.RADICE
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "piani").mkdir()
            piano_di_ieri = piano.nuovo("2026-12-31_22", {n: [f"Sleep, {n}.", f"Morning work of {n}."] for n in ORDINE})
            piano_di_ieri["correzioni"] = [dict(ora="x", chi=["Vera"], perche="x", prima={"Vera": "An old text."})]
            (Path(d) / "piani" / "2026-12-31_22.json").write_text(json.dumps(piano_di_ieri), encoding="utf-8")
            (Path(d) / "piani" / "2026-12-20_22.json").write_text(json.dumps(piano_di_ieri), encoding="utf-8")
            try:
                gear.RADICE = Path(d)
                trovati = gear.testi_dei_piani("2027-01-01_02")
            finally:
                gear.RADICE = vera
        self.assertEqual(len(trovati), 2 * len(ORDINE) + 1)   # il piano del 31, non quello del 20
        self.assertIn(dict(testo="Morning work of Nyx.", chi="Nyx", turno="2027-01-01_06", vecchio=False), trovati)
        self.assertIn(dict(testo="An old text.", chi="Vera", turno=None, vecchio=True), trovati)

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
        self.assertLess(len(riga), 900)
        self.assertIn("delete window[k]", riga)  # «pronto» vale solo per le funzioni appena riattivate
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
