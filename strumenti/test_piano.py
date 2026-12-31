"""Prove del piano semplice e della lettura delle schede, con dati fittizi."""
import json
import shutil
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
            self.assertEqual(fatto.returncode, 1)                   # gli ordini ci sono, mancano le righe brevi
            self.assertEqual(fatto.stdout.count("manca la riga breve"), len(ORDINE))
            righe = Path(d) / "righe.json"
            righe.write_text(json.dumps({n: [f"The work of {n}."] for n in ORDINE}), encoding="utf-8")
            fatto = giro("breve", str(f), str(righe))
            self.assertEqual((fatto.returncode, fatto.stdout.strip()), (0, "completo"))

    def test_un_testo_cambiato_torna_da_rileggere(self):
        p = self.tutti()
        self.assertEqual(piano.segna_tutti(p, {n: [piano.impronta(f"Do the work of {n}."), None] for n in ORDINE}), [])
        self.assertTrue(piano.completo(p))
        p["testi"]["Nyx"][0] = "Do something else."
        self.assertEqual(piano.manca(p), ["Nyx casella 1: il testo è cambiato dopo la rilettura"])
        p = self.tutti()
        piano.segna_tutti(p, {n: [piano.impronta(f"Do the work of {n}."), None] for n in ORDINE})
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
| Ibisco | Kacia | [scade 2026-12-29_18] Midnight of Dec 28: la chiede Vera. Al giro delle 22:35: se i fasci sono a bagno |
| Macchine | Aron | [scade 2026-12-30_14] al giro delle 22:35 quali ha fatto |
| Mulino | Durin | [scade 2026-12-30_14] Pre-dawn of Dec 29: riposo. Poi le sfere |
| Lontana | — | [scade 2026-12-30_14] Midnight of Dec 280 e giro delle 06:35 |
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

    # --- dopo il terzo controllo di ChatGPT, 28 dicembre 2026 ---

    def notte(self, turno="2026-12-28_22"):
        """Un piano della Midnight, di quelli nuovi: due caselle a testa, con le righe brevi."""
        testi = {n: [f"Sleep, {n}.", f"Morning work of {n}."] for n in ORDINE}
        return piano.nuovo(turno, testi, brevi={n: [f"{n} sleeps.", f"{n} works."] for n in ORDINE})

    def sul_sito(self, p, dopo=None):
        """Ciò che il server restituisce quando sul sito c'è tutto il piano."""
        future = piano._future(p, dopo)
        return {n: ([piano.impronta(p["testi"][n][i - 1]) for i in future] + [None, None])[:2] for n in ORDINE}

    def test_in_un_piano_nuovo_la_spunta_senza_impronta_non_vale(self):
        p = self.notte()
        self.assertEqual(piano.segna_tutti(p, self.sul_sito(p)), [])
        self.assertTrue(piano.completo(p))
        del p["verificati"]["Nyx"]["1"]                       # resta `riletti`, sparisce l'impronta
        p["testi"]["Nyx"][0] = "Do something else."
        self.assertEqual(piano.manca(p), ["Nyx casella 1: da rileggere dal sito"])
        del p["verificati"]                                   # nemmeno togliendo tutta la voce
        self.assertEqual(len(piano.manca(p)), 2 * len(ORDINE))
        vecchio = self.notte("2026-12-27_22")                 # un piano di prima delle impronte resta com'era
        vecchio["riletti"] = {n: [1, 2] for n in ORDINE}; del vecchio["verificati"]
        self.assertTrue(piano.storico(vecchio) and piano.completo(vecchio))
        self.assertFalse(piano.storico(p))

    def test_manca_non_dice_completo_oltre_i_turni_del_piano(self):
        p = self.notte()                                      # nessuna casella riletta
        for dopo in ("2026-12-29_06", "2026-12-30_02", "domani", "2026-12-28_18", 3):
            with self.subTest(dopo=dopo), self.assertRaises(ValueError):
                piano.manca(p, dopo=dopo)
            with self.subTest(dopo=dopo), self.assertRaises(ValueError):
                piano.completo(p, dopo=dopo)
        self.assertEqual(len(piano.manca(p, dopo="2026-12-29_02")), len(ORDINE))
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.json"
            f.write_text(json.dumps(p), encoding="utf-8")
            for dopo in ("2026-12-29_06", "2026-12-31_22", "domani"):
                fatto = subprocess.run([sys.executable, str(Path(piano.__file__)), "manca", str(f), "--dopo", dopo], capture_output=True, text=True)
                self.assertNotEqual(fatto.returncode, 0, dopo)
                self.assertNotIn("completo", fatto.stdout + fatto.stderr, dopo)

    def test_cio_che_la_rilettura_trova_fuori_posto_resta_aperto(self):
        p = self.notte()
        self.assertEqual(piano.segna_tutti(p, self.sul_sito(p)), [])
        al_predawn = self.sul_sito(p, "2026-12-29_02")
        al_predawn["Gromm"][1] = piano.impronta("A text nobody planned.")
        in_piu = "Gromm: sul sito c'è una casella in più, che questo piano non prevede"
        self.assertEqual(piano.segna_tutti(p, al_predawn, dopo="2026-12-29_02"), [in_piu])
        self.assertEqual(piano.manca(p, dopo="2026-12-29_02"), [in_piu])      # il piano se lo ricorda
        self.assertFalse(piano.completo(p, dopo="2026-12-29_02"))
        p = json.loads(json.dumps(p))                                          # anche dopo essere passato dal file
        self.assertEqual(piano.manca(p, dopo="2026-12-29_02"), [in_piu])
        # voluta, scritta a mano da Davide: vale per quel testo, non per un altro
        self.assertEqual(piano.segna_tutti(p, al_predawn, dopo="2026-12-29_02", in_piu=["Gromm"]), [])
        self.assertTrue(piano.completo(p, dopo="2026-12-29_02"))
        self.assertEqual(piano.segna_tutti(p, al_predawn, dopo="2026-12-29_02"), [])
        al_predawn["Gromm"][1] = piano.impronta("Yet another text.")
        self.assertEqual(piano.segna_tutti(p, al_predawn, dopo="2026-12-29_02"), [in_piu])
        al_predawn["Gromm"][1] = None                                          # tolta dal sito: la rilettura chiude
        self.assertEqual(piano.segna_tutti(p, al_predawn, dopo="2026-12-29_02"), [])
        self.assertTrue(piano.completo(p, dopo="2026-12-29_02"))

    def test_un_personaggio_non_riletto_tiene_le_spunte_ma_il_piano_resta_aperto(self):
        p = self.notte()
        self.assertEqual(piano.segna_tutti(p, self.sul_sito(p)), [])
        monca = self.sul_sito(p); monca["Durin"] = None; del monca["Vera"]
        guai = piano.segna_tutti(p, monca)
        self.assertEqual(guai, ["Vera: il server non l'ha riletto", "Durin: il server non l'ha riletto"])
        self.assertEqual((p["riletti"]["Durin"], p["riletti"]["Vera"]), ([1, 2], [1, 2]))
        self.assertEqual(piano.manca(p), guai)
        self.assertEqual(piano.segna_tutti(p, self.sul_sito(p)), [])
        self.assertTrue(piano.completo(p))
        with self.assertRaisesRegex(ValueError, "serverImpronte"):
            piano.segna_tutti(p, [1, 2])

    def test_segna_su_una_casella_discordante_toglie_la_spunta(self):
        p = self.notte()
        piano.segna_tutti(p, self.sul_sito(p))
        with self.assertRaisesRegex(ValueError, "torna da rileggere"):
            piano.segna(p, "Iris", 2, impronta_letta=piano.impronta("Something else."))
        self.assertEqual((p["riletti"]["Iris"], list(p["verificati"]["Iris"])), ([1], ["1"]))
        self.assertEqual(piano.manca(p), ["Iris casella 2: da rileggere dal sito"])
        with tempfile.TemporaryDirectory() as d:                               # da terminale la spunta tolta si salva
            f = Path(d) / "p.json"
            piano.segna(p, "Iris", 2, "Morning work of Iris.")
            f.write_text(json.dumps(p), encoding="utf-8")
            altra = [str(x) for x in piano.impronta("Something else.")]
            fatto = subprocess.run([sys.executable, str(Path(piano.__file__)), "segna", str(f), "Iris", "2", *altra], capture_output=True, text=True)
            self.assertEqual(fatto.returncode, 1)
            self.assertIn("Iris casella 2: da rileggere dal sito", fatto.stdout)
            self.assertEqual(json.loads(f.read_text(encoding="utf-8"))["riletti"]["Iris"], [1])

    def test_le_impronte_a_due_numeri_di_prima_valgono_ancora(self):
        nuova = piano.impronta("Do the work.")
        self.assertEqual(len(nuova), 3)
        self.assertTrue(piano.stessa(nuova[:2], nuova) and piano.stessa(nuova, nuova[:2]))
        self.assertFalse(piano.stessa(nuova[:1], nuova) or piano.stessa(None, nuova) or piano.stessa(nuova, [nuova[0], nuova[1], 7]))
        # due testi che ingannano la prima impronta (stessa lunghezza, stesso conto a base 31) non ingannano la seconda
        self.assertEqual(piano.impronta("Aa")[:2], piano.impronta("BB")[:2])
        self.assertFalse(piano.stessa(piano.impronta("Aa"), piano.impronta("BB")))
        p = self.notte()
        vecchie = {n: [x[:2] for x in v if x] + [None] * v.count(None) for n, v in self.sul_sito(p).items()}  # sito.js di prima
        self.assertEqual(piano.segna_tutti(p, vecchie), [])
        self.assertTrue(piano.completo(p))

    def test_correggi_non_lascia_la_riga_breve_di_prima(self):
        p = self.notte()
        piano.segna_tutti(p, self.sul_sito(p))
        self.assertEqual(piano.brevi_mancanti(p), [])
        piano.correggi(p, "Julia", 2, "Run the brine cells.", "Davide", "2026-12-29T02:40Z")
        self.assertEqual(p["in_breve"]["Julia"], ["Julia sleeps.", ""])
        self.assertEqual(piano.brevi_mancanti(p), ["Julia casella 2: manca la riga breve"])
        self.assertEqual(piano.manca(p), ["Julia casella 2: da rileggere dal sito"])
        piano.correggi(p, "Iris", 2, "Rifle the third barrel.", "Davide", "2026-12-29T02:41Z", "Iris rifles the third barrel.")
        self.assertEqual(p["in_breve"]["Iris"][1], "Iris rifles the third barrel.")
        piano.metti_brevi(p, {"Julia": ["Julia sleeps.", "Julia runs the cells."]})
        self.assertEqual(piano.brevi_mancanti(p), [])
        p["testi"]["Nyx"][0] = "A text changed by hand."          # cambiato senza passare da correggi
        self.assertEqual(piano.brevi_mancanti(p), ["Nyx casella 1: la riga breve parla del testo di prima"])
        self.assertEqual(piano.brevi_mancanti(p, dopo="2026-12-29_02"), [])  # la casella girata non si guarda più
        senza = piano.nuovo("2026-12-29_06", {n: ["Work."] for n in ORDINE})
        self.assertEqual(len(piano.brevi_mancanti(senza)), len(ORDINE))
        with self.assertRaisesRegex(ValueError, "non l'ordine"):
            piano.nuovo("2026-12-28_22", {n: ["Sleep.", None] for n in ORDINE}, brevi={"Vera": ["Sleeps.", "Works."]})

    # --- dopo il quarto controllo di ChatGPT, 28 dicembre 2026: ciò che arriva storto si rifiuta prima di toccare il piano ---

    def da_terminale(self, *argomenti):
        r = subprocess.run([sys.executable, str(Path(piano.__file__)), *map(str, argomenti)], capture_output=True, text=True)
        return r.returncode, (r.stdout + r.stderr).strip()

    def test_un_file_che_non_c_e_non_diventa_un_ordine(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.json"
            f.write_text(json.dumps(self.notte()), encoding="utf-8")
            prima = f.read_text(encoding="utf-8")
            rc, o = self.da_terminale("correggi", f, "Nyx", 2, Path(d) / "inesistente.txt", "prova", "nuova sintesi")
            self.assertNotEqual(rc, 0)
            self.assertIn("non c'è", o)
            self.assertEqual(f.read_text(encoding="utf-8"), prima)
            (Path(d) / "nuovo.txt").write_text("You, Nyx, tan the hides this morning.\n", encoding="utf-8")
            rc, o = self.da_terminale("correggi", f, "Nyx", 2, Path(d) / "nuovo.txt", "prova", "Nyx tans the hides.")
            dopo = json.loads(f.read_text(encoding="utf-8"))
            self.assertEqual((dopo["testi"]["Nyx"][1], dopo["in_breve"]["Nyx"][1]), ("You, Nyx, tan the hides this morning.", "Nyx tans the hides."))
            for comando in (("nuovo", "2026-12-29_06", Path(d) / "manca.json"), ("breve", f, Path(d) / "manca.json"), ("segna-tutti", f, Path(d) / "manca.json"), ("manca", Path(d) / "manca.json")):
                rc, o = self.da_terminale(*comando)
                self.assertNotEqual(rc, 0, comando)
                self.assertNotIn("Traceback", o, comando)

    def test_la_casella_e_una_di_quelle_del_piano(self):
        for casella in (0, -1, 3, "1", True, None):
            p = self.notte()
            come_era = json.dumps(p)
            for prova in (lambda: piano.correggi(p, "Nyx", casella, "A new text.", "prova", "ora"), lambda: piano.segna(p, "Nyx", casella, "Sleep, Nyx."),
                          lambda: piano._breve(p, "Nyx", casella, "Una riga.")):
                with self.subTest(casella=casella), self.assertRaisesRegex(ValueError, "non c'è, questo piano ne ha 2"):
                    prova()
            self.assertEqual(json.dumps(p), come_era)
        with self.assertRaisesRegex(ValueError, "Personaggio sconosciuto"):
            piano.correggi(self.notte(), "Aron", 1, "A new text.", "prova", "ora")
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.json"; f.write_text(json.dumps(self.notte()), encoding="utf-8"); prima = f.read_text(encoding="utf-8")
            (Path(d) / "t.txt").write_text("A new text.", encoding="utf-8")
            for casella in ("0", "-1", "3", "due"):
                rc, o = self.da_terminale("correggi", f, "Nyx", casella, Path(d) / "t.txt", "prova", "riga")
                self.assertNotEqual(rc, 0, casella)
                self.assertEqual(f.read_text(encoding="utf-8"), prima, casella)

    def test_un_opzione_scritta_male_non_passa_per_nessuna_opzione(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "p.json"
            p = self.notte()
            piano.segna_tutti(p, self.sul_sito(p))
            f.write_text(json.dumps(p), encoding="utf-8")
            residue = Path(d) / "lette.json"
            residue.write_text(json.dumps(self.sul_sito(p, "2026-12-29_02")), encoding="utf-8")
            spunte = lambda: sum(len(v) for v in json.loads(f.read_text(encoding="utf-8"))["riletti"].values())
            for scritta in (["--dopo=2026-12-29_02"], ["--dopo", "2026-12-29_02"]):      # le due scritture valgono uguale
                rc, o = self.da_terminale("segna-tutti", f, residue, *scritta)
                self.assertEqual((rc, o, spunte()), (0, "completo", 22), scritta)
            for storta in (["--dopo"], ["--dopo="], ["--dop", "2026-12-29_02"], ["--dopo=2026-12-29_06"], ["--dopo", "2026-12-32_02"],
                           ["--dopo", "2026-12-29_02", "--dopo", "2026-12-29_02"], ["--sostituisci"], ["di troppo"]):
                rc, o = self.da_terminale("segna-tutti", f, residue, *storta)
                self.assertNotEqual(rc, 0, storta)
                self.assertNotIn("completo", o.split("\n")[0], storta)
                self.assertEqual(spunte(), 22, storta)                                   # nessuna spunta persa
            for storta in (["--dopo=2026-12-29_06"], ["--dopo"], ["--dopo", "2026-12-32_02"], ["--dopo=domani"]):
                rc, o = self.da_terminale("manca", f, *storta)
                self.assertNotEqual(rc, 0, storta)
                self.assertNotEqual(o, "completo", storta)
            self.assertEqual(self.da_terminale("manca", f, "--dopo=2026-12-29_02"), (0, "completo"))
        vecchio = piano.RADICE / "piani" / "2026-12-27_22.json"                       # il caso trovato sul repo vero
        rc, o = self.da_terminale("manca", vecchio, "--dopo=2026-12-28_06")
        self.assertNotEqual(rc, 0)
        self.assertNotIn("completo", o)
        with self.assertRaises(ValueError):
            piano.fase("2026-12-32_02")
        with self.assertRaises(ValueError):
            piano.fase("2026-02-30_06")

    def test_una_risposta_monca_del_server_non_chiude_niente(self):
        p = self.notte()
        piano.segna_tutti(p, self.sul_sito(p))
        al_predawn = self.sul_sito(p, "2026-12-29_02")
        al_predawn["Nyx"][1] = piano.impronta("A text nobody planned.")
        in_piu = "Nyx: sul sito c'è una casella in più, che questo piano non prevede"
        self.assertEqual(piano.segna_tutti(p, al_predawn, dopo="2026-12-29_02"), [in_piu])
        for monca in ([al_predawn["Nyx"][0]], [], [al_predawn["Nyx"][0], None, None], [al_predawn["Nyx"][0], "testo"], [[1, 2, 3, 4], None], "x"):
            al_predawn["Nyx"] = monca
            guai = piano.segna_tutti(p, al_predawn, dopo="2026-12-29_02")
            self.assertEqual(guai, ["Nyx: il server non l'ha riletto"], monca)       # non conferma che la seconda sia vuota
            self.assertFalse(piano.completo(p, dopo="2026-12-29_02"), monca)
            self.assertEqual(p["riletti"]["Nyx"], [1, 2], monca)                      # e non toglie le spunte che c'erano

    def test_un_piano_con_le_destinazioni_sbagliate_non_si_usa(self):
        for guasto in (lambda p: p["destinazioni"].pop(), lambda p: p["destinazioni"].append("2026-12-29_10"), lambda p: p["destinazioni"].reverse(),
                       lambda p: p["testi"]["Nyx"].pop(), lambda p: p["testi"].pop("Durin"), lambda p: p.pop("riletti"), lambda p: p.update(turno="ieri")):
            p = self.notte()
            piano.segna_tutti(p, self.sul_sito(p))
            guasto(p)
            for uso in (lambda: piano.manca(p), lambda: piano.completo(p), lambda: piano.segna_tutti(p, {}), lambda: piano.brevi_mancanti(p),
                        lambda: piano.segna(p, "Vera", 1, "Sleep, Vera."), lambda: piano.correggi(p, "Vera", 1, "New.", "x", "ora")):
                with self.assertRaises(ValueError):
                    uso()

    def test_in_un_piano_nuovo_la_riga_breve_porta_l_impronta(self):
        p = self.notte()
        piano.segna_tutti(p, self.sul_sito(p))
        p["testi"]["Nyx"][1] = "Changed by hand."
        piano.segna(p, "Nyx", 2, "Changed by hand.")
        p["breve_di"]["Nyx"][1] = None                          # tolta l'impronta: la riga di prima passerebbe per buona
        self.assertEqual(piano.brevi_mancanti(p), ["Nyx casella 2: la riga breve non è legata al suo testo, rimetterla con piano.py breve"])
        del p["breve_di"]
        self.assertEqual(len(piano.brevi_mancanti(p)), 2 * len(ORDINE))
        vecchio = self.notte("2026-12-27_22"); del vecchio["breve_di"]   # un piano di prima resta com'era
        self.assertEqual(piano.brevi_mancanti(vecchio), [])

    def test_le_scadenze_dicono_che_cosa_chiedono(self):
        attese = ATTESE + """
| Cosa | Chi | Quando |
|---|---|---|
| Ibisco | Kacia | [scade 2026-12-29_18] Midnight of Dec 28: la chiede Vera. Al giro delle 22:35: se i fasci sono a bagno |
| Canne, due forate alla Midnight of Dec 28 | Iris | [scade 2026-12-29_02] Al giro delle 22:35: se sono due la riga si chiude |
| Forno | Lollino | [scade 2026-12-29_06] Per il Morning of Dec 29: il controllo per primo |
| Lampada, di Baldrik dal Pre-dawn of Dec 29 | Baldrik, vista alla Midnight of Dec 28 | Al bisogno |
| Console | — | [scade 2026-12-29_02] richiamo |
"""
        dest = ["2026-12-29_02", "2026-12-29_06"]
        perche = {r.split("|")[1].strip().split(",")[0]: piano.perche(r, dest) for r in piano.righe_attese(attese)}
        self.assertEqual(perche["Ibisco"], (["Midnight of Dec 28", "giro delle 22:35"], [], []))
        self.assertEqual(perche["Canne"], (["giro delle 22:35"], [], ["scade 2026-12-29_02"]))
        self.assertEqual(perche["Forno"], ([], ["Morning of Dec 29"], ["scade 2026-12-29_06"]))
        self.assertEqual(perche["Volt"][:2], ([], ["ogni Pre-dawn"]))
        self.assertEqual(perche["Lampada"], ([], [], []))  # nomi nella storia, non nel da farsi
        gruppi = [[r.split("|")[1].strip().split(",")[0] for _, r in righe] for _, righe in piano.dovute(dest, attese)]
        self.assertEqual(gruppi, [["Ibisco", "Canne"], ["Fonte", "Volt", "Forno"], ["Stazione", "Console"]])
        self.assertEqual(sum(map(len, gruppi)), len(piano.scadenze(dest, attese)))  # ogni riga in un gruppo solo
        fatto = subprocess.run([sys.executable, str(Path(piano.__file__)), "scadenze", *dest], capture_output=True, text=True)
        self.assertEqual(fatto.returncode, 0)
        self.assertTrue(fatto.stdout.startswith(("VERIFICARE", "ORDINARE", "GIÀ ORDINATO", "SCADUTE", "SE SUCCEDE")), fatto.stdout[:80])
        condizioni = piano.a_condizione()
        self.assertTrue(all(f"- {cosa} · {che}" in fatto.stdout for cosa, che in condizioni) and (not condizioni or "SE SUCCEDE" in fatto.stdout))
        self.assertEqual([t for t, _ in piano.a_condizione("| Cosa | Chi e dove | Da dove nasce | Quando, e che cosa si guarda |\n|---|---|---|---|\n"
                                                           "| **Ospiti** | Zone D | — | [se compaiono in una cronaca] Riserbo |\n| **Forno** | Lollino | Vera | [scade 2026-12-29_06] Morning of Dec 29 |\n")], ["**Ospiti**"])


def scheda(n, voci, scene=("Una scena",), **altro):
    s = {**dict(nome=n + " Cognome", salute="Healthy", luogo="Zone D", zona="Volcanic Mouth",
                prima="", seconda=None, voci=list(voci), scene=list(scene)), **altro}
    if s.get("turno") and "intestazione" not in altro:  # una scheda che mostra un turno ha la sua cronaca
        s["intestazione"] = f"{s['turno']}\n\n{s['nome']} has entered the phase with the instructions Do the work.\n\n3m ago"
    return s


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
        del buona["Durin"]["intestazione"]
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


class TestTurniGirati(unittest.TestCase):
    """Dopo che un turno è girato: le sue caselle non si toccano, e ciò che resta sul sito va riletto di nuovo."""

    def setUp(self):
        self.cartella = Path(tempfile.mkdtemp())
        self.testi = {n: [f"Sleep well, {n}.", f"Do the morning work of {n}."] for n in ORDINE}
        self.brevi = {n: [f"{n} sleeps.", f"{n} works."] for n in ORDINE}
        self.p = piano.nuovo("2026-12-28_22", json.loads(json.dumps(self.testi)), brevi=self.brevi)
        piano.segna_tutti(self.p, {n: [gear.impronta_testo(t[0]), gear.impronta_testo(t[1])] for n, t in self.testi.items()})
        self.f = self.cartella / "piano.json"
        self.f.write_text(json.dumps(self.p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        self.scorse = {n: [gear.impronta_testo(t[1]), None] for n, t in self.testi.items()}  # il sito dopo il Pre-dawn

    def tearDown(self):
        shutil.rmtree(self.cartella)

    def file(self, nome, testo):
        f = self.cartella / nome
        f.write_text(testo if isinstance(testo, str) else json.dumps(testo, ensure_ascii=False), encoding="utf-8")
        return str(f)

    def test_completo_alla_midnight_non_basta_dopo_il_predawn(self):
        self.assertTrue(piano.completo(self.p))
        manca = piano.manca(self.p, dopo="2026-12-29_02")
        self.assertEqual(len(manca), len(ORDINE))
        self.assertIn("Nyx casella 2: da rileggere dal sito (la spunta è di prima che girasse Pre-dawn)", manca)
        self.assertEqual(piano.segna_tutti(self.p, self.scorse, dopo="2026-12-29_02"), [])
        self.assertTrue(piano.completo(self.p, dopo="2026-12-29_02"))
        self.assertEqual(self.p["riletti_al"]["Nyx"], {"1": "2026-12-28_22", "2": "2026-12-29_02"})

    def test_se_il_morning_e_sparito_dal_sito_si_vede(self):
        self.scorse["Nyx"] = [None, None]
        guai = piano.segna_tutti(self.p, self.scorse, dopo="2026-12-29_02")
        self.assertEqual(guai, ["Nyx casella 2: sul sito è vuota"])
        self.assertEqual(piano.manca(self.p, dopo="2026-12-29_02"), ["Nyx casella 2: da rileggere dal sito"])

    def test_con_dopo_la_casella_passata_non_si_corregge_e_il_file_resta_com_era(self):
        prima = self.f.read_bytes()
        nuovo = self.file("nuovo.txt", "Different text.")
        for comando in (["correggi", str(self.f), "Nyx", "1", nuovo, "prova", "sintesi", "--dopo", "2026-12-29_02"],
                        ["segna", str(self.f), "Nyx", "1", *map(str, gear.impronta_testo(self.testi["Nyx"][0])), "--dopo", "2026-12-29_02"],
                        ["breve", str(self.f), self.file("righe.json", {"Nyx": ["Nyx does something else.", "Nyx lavora."]}), "--dopo", "2026-12-29_02"]):
            with self.assertRaisesRegex(ValueError, "già girato"):
                piano.terminale(comando)
            self.assertEqual(self.f.read_bytes(), prima, comando[0])
        # la casella che deve ancora girare si corregge, e torna da rileggere
        self.assertEqual(piano.terminale(["segna-tutti", str(self.f), self.file("lette.json", self.scorse), "--dopo", "2026-12-29_02"]), ("completo", 0))
        scritto, codice = piano.terminale(["correggi", str(self.f), "Nyx", "2", nuovo, "prova", "Nyx does something else.", "--dopo", "2026-12-29_02"])
        self.assertEqual((scritto, codice), ("Nyx casella 2: da rileggere dal sito", 1))
        p = json.loads(self.f.read_text(encoding="utf-8"))
        self.assertEqual((p["testi"]["Nyx"], p["in_breve"]["Nyx"]), (["Sleep well, Nyx.", "Different text."], ["Nyx sleeps.", "Nyx does something else."]))

    def test_un_dopo_che_non_esiste_si_rifiuta_anche_se_il_turno_girato_si_sa_gia(self):
        vera = piano.RADICE
        piano.RADICE = self.cartella
        try:
            (self.cartella / "piani").mkdir()
            (self.cartella / "letture").mkdir()
            f = self.cartella / "piani" / "2026-12-28_22.json"
            f.write_text(self.f.read_text(encoding="utf-8"), encoding="utf-8")
            (self.cartella / "letture" / "2026-12-29_02.json").write_text("{}", encoding="utf-8")  # il Pre-dawn è girato: il programma lo sa da sé
            prima = f.read_bytes()
            nuovo = self.file("nuovo.txt", "Different text.")
            for dopo in ("2026-02-31_06", "2026-12-33_06", "2026-12-29_03", "2026-12-28_18"):
                for comando in (["manca", str(f)], ["segna-tutti", str(f), self.file("lette.json", self.scorse)], ["correggi", str(f), "Nyx", "2", nuovo, "prova", "sintesi"]):
                    with self.assertRaisesRegex(ValueError, "--dopo vuole un turno da 2026-12-28_22 in poi"):
                        piano.terminale(comando + ["--dopo", dopo])
                    self.assertEqual(f.read_bytes(), prima, (comando[0], dopo))
            self.assertEqual(piano.terminale(["manca", str(f), "--dopo", "2026-12-28_22"])[1], 1)  # un --dopo vero ma vecchio: vale il turno già girato
            # un piano con un turno già girato non si rifà da capo
            with self.assertRaisesRegex(ValueError, "Pre-dawn è già girato, la sua lettura è salvata. Il piano non si rifà da capo"):
                piano.terminale(["nuovo", "2026-12-28_22", self.file("testi.json", {"testi": self.testi, "in_breve": self.brevi}), "--sostituisci"])
            self.assertEqual(f.read_bytes(), prima)
            for rovinato in (prima[:300], json.dumps({**json.loads(prima), "destinazioni": ["2026-12-29_06"]}).encode()):  # troncato, o senza il turno girato
                f.write_bytes(rovinato)
                with self.assertRaisesRegex(ValueError, "Pre-dawn è già girato"):  # i turni del piano si ricavano dal turno risolto, non dal file
                    piano.terminale(["nuovo", "2026-12-28_22", self.file("testi.json", {"testi": self.testi, "in_breve": self.brevi}), "--sostituisci"])
                self.assertEqual(f.read_bytes(), rovinato)
            f.write_bytes(prima)
            # col turno risolto sbagliato: il piano «di dopo il Pre-dawn» non esiste, ma il suo turno, il Morning, è già girato
            (self.cartella / "letture" / "2026-12-29_06.json").write_text("{}", encoding="utf-8")
            morning = self.file("morning.json", {"testi": {n: [t[1]] for n, t in self.testi.items()}, "in_breve": {n: ["Unchecked summary"] for n in self.testi}})
            with self.assertRaisesRegex(ValueError, "2026-12-29_02.json non si scrive: è il piano di dopo Pre-dawn of Dec 29, e Morning è già girato"):
                piano.terminale(["nuovo", "2026-12-29_02", morning])
            self.assertFalse((self.cartella / "piani" / "2026-12-29_02.json").exists())                # la richiesta del turno chiuso resta quella di allora
            noon = self.file("noon.json", {"testi": {n: [f"Do the noon work of {n}."] for n in self.testi}, "in_breve": {n: [f"{n} works."] for n in self.testi}})
            self.assertTrue(piano.terminale(["nuovo", "2026-12-29_06", noon])[0].endswith("2026-12-29_06.json"))  # il piano per un turno che deve ancora girare si scrive
            (self.cartella / "piani" / "2026-12-29_06.json").unlink()
            (self.cartella / "letture" / "2026-12-29_06.json").unlink()
            (self.cartella / "letture" / "2026-12-29_02.json").unlink()                              # prima che giri, rifarlo da capo si può
            self.assertTrue(piano.terminale(["nuovo", "2026-12-28_22", self.file("testi.json", {"testi": self.testi, "in_breve": self.brevi}), "--sostituisci"])[0].endswith("2026-12-28_22.json"))
        finally:
            piano.RADICE = vera

    def test_il_mese_scritto_in_un_attesa_conta(self):
        self.assertTrue(piano.nomina("Pre-dawn of Dec 30: a mention", "2026-12-30_02"))
        self.assertFalse(piano.nomina("Pre-dawn of Jan 30: a mention", "2026-12-30_02"))
        self.assertFalse(piano.nomina("Pre-dawn of Dec 300: no", "2026-12-30_02"))
        riga = "| **Console** | Vera | Davide | [scade 2027-01-30_02] Pre-dawn of Jan 30: un richiamo dentro un lavoro vero |"
        self.assertEqual(piano.perche(riga, ["2026-12-30_02", "2026-12-30_06"]), ([], [], []))        # un mese prima non è da ordinare
        self.assertEqual(piano.perche(riga, ["2027-01-30_02"])[1:], (["Pre-dawn of Jan 30"], ["scade 2027-01-30_02"]))
        self.assertEqual(piano.perche(riga.replace("Jan 30", "Dec 30"), ["2026-12-30_02", "2026-12-30_06"])[1], ["Pre-dawn of Dec 30"])

    def test_un_turno_si_nomina_in_una_forma_sola(self):
        """La pagina è in inglese (Davide, 29 dicembre 2026): «Midnight of Dec 28», e le altre forme si riconoscono come sbagliate."""
        self.assertEqual(piano.nome_turno("2026-12-28_22"), "Midnight of Dec 28")
        self.assertEqual([piano.nome_turno(f"2027-{m:02}-05_06").split()[2] for m in range(1, 13)], list(piano.MESI))
        for storta in ("Midnight del 28", "Evening del 29 dicembre", "Pre-dawn dell'1", "Midnight of 28", "Midnight of the 28th: rest", "Midnight of December 28", "Midnight, Dec 28", "Midnight on Dec 28"):
            self.assertTrue(piano.STORTO.search(storta), storta)
            self.assertFalse(piano.NOMINATO.search(storta), storta)
        for buona in ("Midnight of Dec 28", "in the Evening and Midnight of Dec 27", "at the Noon of Dec 28, 14 bundles", "Morning, then sleep", "At Midnight 80 bricks were ready", "Dec 28, 03:46"):
            self.assertFalse(piano.STORTO.search(buona), buona)

    def test_una_riga_breve_in_italiano_si_rifiuta(self):
        p = piano.nuovo("2026-12-29_06", {n: ["Work."] for n in ORDINE})
        with self.assertRaisesRegex(ValueError, "Vera casella 1: la riga breve va scritta in inglese, e qui c'è «della»"):
            piano.metti_brevi(p, {"Vera": ["Vera finisce i pezzi della cella."]})
        piano.metti_brevi(p, {"Vera": ["Vera runs the two soda cells; Kacia finishes the hides and says how many."]})
        self.assertEqual(p["in_breve"]["Vera"], ["Vera runs the two soda cells; Kacia finishes the hides and says how many."])
        for inglese in ("One firing gave 80 good bricks out of 84.", "Al dente, per hour, in a line.", "", "see `turno`"):
            self.assertIsNone(piano.in_italiano(inglese), inglese)
        self.assertEqual(piano.in_italiano("Iris prova la terza canna."), "la")

    def test_un_abitante_con_un_incarico_vuole_la_sua_riga(self):
        testi = {n: ["Sleep until dawn."] for n in ORDINE}
        testi["Nymeris"] = ["Tell Lollino to shape more jars, his first job. Then fire the jars on Lollino's rack. At the end tell Fabbro aloud how many you fired."]
        testi["Vera"] = ["In Zone D send Aron to service the crane and Kacia Binva to weave. Then tell Kacia Binva how many jars stand full."]
        brevi = {n: [f"{n} works."] for n in ORDINE}
        p = piano.nuovo("2026-12-31_06", testi, brevi=brevi)
        # Fabbro sente solo un numero e Arzazi non è nominato: non c'è niente da scrivere
        self.assertEqual([x.split(" casella")[0] for x in piano.brevi_mancanti(p)], ["Kacia", "Lollino", "Aron"])
        self.assertIn("Lollino casella 1: ha un incarico e manca la sua riga breve: «Tell Lollino to shape more jars, his first job.»", piano.brevi_mancanti(p))
        piano.metti_brevi(p, {"Kacia": ["Weaves"], "Lollino": ["Shapes more jars"], "Aron": ["Services the crane"], "Arzazi": [None]})
        self.assertEqual(piano.brevi_mancanti(p), [])
        # cambia il resto dell'ordine: la riga vale ancora; cambia l'incarico: non vale più
        piano.correggi(p, "Nymeris", 1, testi["Nymeris"][0].replace("how many you fired", "how many are sound"), "prova", "ora", "Nymeris fires.")
        self.assertEqual(piano.brevi_mancanti(p), [])
        piano.correggi(p, "Nymeris", 1, testi["Nymeris"][0].replace("shape more jars", "mix mortar"), "prova", "ora", "Nymeris fires.")
        self.assertEqual(piano.brevi_mancanti(p), ["Lollino casella 1: la riga breve parla dell'incarico di prima"])
        with self.assertRaisesRegex(ValueError, "in inglese"):
            piano.metti_brevi(p, {"Lollino": ["Prepara i vasi."]})
        with self.assertRaisesRegex(ValueError, "coi nomi degli undici e degli abitanti"):
            piano.metti_brevi(p, {"Reptile": ["Sleeps."]})

    def test_le_righe_brevi_dei_turni_girati_si_possono_ripetere_ma_non_cambiare(self):
        piano.terminale(["segna-tutti", str(self.f), self.file("lette.json", self.scorse), "--dopo", "2026-12-29_02"])
        legame = json.loads(self.f.read_text(encoding="utf-8"))["breve_di"]["Iris"][0]
        scritto, codice = piano.terminale(["breve", str(self.f), self.file("righe.json", {"Iris": ["Iris sleeps.", "Iris tests the barrel."]}), "--dopo", "2026-12-29_02"])
        self.assertEqual((scritto, codice), ("completo", 0))
        p = json.loads(self.f.read_text(encoding="utf-8"))
        self.assertEqual((p["in_breve"]["Iris"], p["breve_di"]["Iris"][0]), (["Iris sleeps.", "Iris tests the barrel."], legame))

    def test_un_piano_del_repo_sa_da_solo_quali_turni_sono_girati(self):
        f = piano.RADICE / "piani" / "2026-12-28_18.json"  # il suo solo turno, la Midnight del 28, ha la lettura salvata
        self.assertEqual(piano.girato(json.loads(f.read_text(encoding="utf-8")), f), "2026-12-28_22")
        self.assertIsNone(piano.girato(self.p, self.f))  # una copia fuori dal repo: vale solo --dopo
        prima = f.read_bytes()
        with self.assertRaisesRegex(ValueError, "Nessuna casella di questo piano viene dopo 2026-12-28_22"):
            piano.terminale(["correggi", str(f), "Nyx", "1", self.file("nuovo.txt", "Different text."), "prova", "sintesi"])
        self.assertEqual(f.read_bytes(), prima)

    def test_una_sola_frase_di_ripiego_per_giro_anche_alla_midnight(self):
        ripiego = "If it is already finished, go straight on to sorting cloth. "
        testi = json.loads(json.dumps(self.testi))
        testi["Julia"][0] = ripiego + testi["Julia"][0]
        self.assertEqual(piano.ripieghi(piano.nuovo("2026-12-28_22", json.loads(json.dumps(testi)))["testi"]), ["Julia casella 1"])
        testi["Nyx"][1] = ripiego + testi["Nyx"][1]
        with self.assertRaisesRegex(ValueError, "frase di ripiego è in 2 ordini .*Nyx casella 2, Julia casella 1"):
            piano.nuovo("2026-12-28_22", testi)
        p = piano.nuovo("2026-12-28_22", json.loads(json.dumps(self.testi)))
        piano.correggi(p, "Julia", 1, ripiego + "Sleep.", "prova", "2026-12-29T00:10Z")
        prima = json.dumps(p, sort_keys=True)
        with self.assertRaisesRegex(ValueError, "frase di ripiego"):
            piano.correggi(p, "Nyx", 2, ripiego + "Work.", "prova", "2026-12-29T00:11Z")
        self.assertEqual(json.dumps(p, sort_keys=True), prima)
        piano.correggi(p, "Julia", 1, ripiego + "Sleep until dawn.", "prova", "2026-12-29T00:12Z")  # cambiare quella che c'è si può

    def test_al_predawn_il_morning_gia_scritto_non_e_da_ordinare(self):
        (self.cartella / "piani").mkdir()
        (self.cartella / "piani" / "2026-12-28_22.json").write_text(json.dumps(self.p), encoding="utf-8")
        self.assertEqual(piano.gia_scritti(["2026-12-29_06"], self.cartella), ["2026-12-29_06"])
        self.assertEqual(piano.gia_scritti(["2026-12-29_10"], self.cartella), [])
        self.p["testi"]["Durin"][1] = None
        (self.cartella / "piani" / "2026-12-28_22.json").write_text(json.dumps(self.p), encoding="utf-8")
        self.assertEqual(piano.gia_scritti(["2026-12-29_02", "2026-12-29_06"], self.cartella), ["2026-12-29_02"])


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

    def test_di_un_gear_cambiato_escono_solo_le_righe_cambiate(self):
        """La pagina ricorda il Gear che il workspace ha già: escono i posti tolti e le righe nuove, e tornano."""
        memoria = {}
        gear.compatta(self.base, self.per_la_pagina, memoria)  # il giro prima: la pagina ha visto il Gear salvato
        vera = self.lettura()
        v = vera["Iris"]["voci"]
        vera["Iris"]["voci"] = ["una riga nuova in testa"] + v[:4] + v[5:] + ["una in coda"]
        leggera = json.loads(json.dumps(gear.compatta(vera, self.per_la_pagina, memoria)))
        self.assertNotIn("voci", leggera["Iris"])
        self.assertEqual(leggera["Iris"]["righe"], {"via": [4], "piu": [[0, "una riga nuova in testa"], [10, "una in coda"]]})
        self.assertEqual([n for n in ORDINE if "righe" in leggera[n] or "voci" in leggera[n]], ["Iris"])
        letture, guai, _ = gear.ricomponi(leggera, self.base, self.testi)
        self.assertEqual((guai, letture["Iris"]["voci"]), ([], vera["Iris"]["voci"]))

    def test_senza_la_memoria_giusta_il_gear_esce_intero(self):
        vera = self.lettura()
        vera["Iris"]["voci"] = vera["Iris"]["voci"] + ["una in coda"]
        for memoria in ({}, {"Iris": {"a": None, "b": ["altra", "lista"]}}, {"Iris": "rotta"}, {"Iris": {"a": [1, 2], "b": None}}):
            leggera = json.loads(json.dumps(gear.compatta(vera, self.per_la_pagina, memoria)))
            self.assertEqual(leggera["Iris"].get("voci"), vera["Iris"]["voci"])
            self.assertNotIn("righe", leggera["Iris"])
            self.assertEqual(memoria["Iris"], {"a": None, "b": vera["Iris"]["voci"]})
            self.assertEqual(memoria["Vera"], {"a": vera["Vera"]["voci"], "b": vera["Vera"]["voci"]})
        self.assertEqual(gear.compatta(vera, self.per_la_pagina), gear.compatta(vera, self.per_la_pagina, {}))

    def test_una_lettura_rifatta_parte_ancora_dal_gear_salvato(self):
        memoria = {}
        gear.compatta(self.base, self.per_la_pagina, memoria)
        a_meta = self.lettura()
        a_meta["Iris"]["voci"] = a_meta["Iris"]["voci"] + ["a metà calcolo"]
        gear.compatta(a_meta, self.per_la_pagina, memoria)  # letta e non salvata: il workspace ha ancora il Gear di prima
        vera = self.lettura()
        vera["Iris"]["voci"] = vera["Iris"]["voci"][1:] + ["finita"]
        leggera = json.loads(json.dumps(gear.compatta(vera, self.per_la_pagina, memoria)))
        self.assertEqual(leggera["Iris"]["righe"], {"via": [0], "piu": [[9, "finita"]]})
        letture, guai, _ = gear.ricomponi(leggera, self.base, self.testi)
        self.assertEqual((guai, letture["Iris"]["voci"]), ([], vera["Iris"]["voci"]))
        # salvata questa, il turno dopo si parte da lei
        nuova_base = {"_base": "2026-12-28_18", **{n: x[:3] for n, x in gear.impronte(letture).items()}}
        dopo = self.lettura()
        dopo["Iris"]["voci"] = vera["Iris"]["voci"] + ["ancora una"]
        leggera = json.loads(json.dumps(gear.compatta(dopo, nuova_base, memoria)))
        self.assertEqual(leggera["Iris"]["righe"], {"via": [], "piu": [[10, "ancora una"]]})
        # una scheda letta male non fa perdere la memoria
        rotta = dict(dopo, Iris={"nome": "Iris", "errore": "non letta"})
        gear.compatta(rotta, nuova_base, memoria)
        self.assertEqual(memoria["Iris"]["b"], dopo["Iris"]["voci"])

    def test_righe_del_gear_storte_non_passano(self):
        memoria = {}
        gear.compatta(self.base, self.per_la_pagina, memoria)
        vera = self.lettura()
        vera["Iris"]["voci"] = vera["Iris"]["voci"][1:] + ["finita"]
        buona = json.loads(json.dumps(gear.compatta(vera, self.per_la_pagina, memoria)))
        for storte in ({"via": [0], "piu": [[9, "finta"]]}, {"via": [3], "piu": [[9, "finita"]]}, {"via": [0, 0], "piu": []}, {"via": [99], "piu": []},
                       {"via": [0], "piu": [[40, "finita"]]}, {"via": "0", "piu": []}, {"piu": []}, None, [], {"via": [0], "piu": [["9", "finita"]]},
                       {"via": [True], "piu": []}, {"via": [0], "piu": [[9]]}, {"via": [0], "piu": [[9, 7]]}, {"via": [-1], "piu": [[9, "finita"]]}):
            leggera = json.loads(json.dumps(buona))
            leggera["Iris"]["righe"] = storte
            _, guai, _ = gear.ricomponi(leggera, self.base, self.testi)
            self.assertEqual([g.split(":")[0] for g in guai], ["Iris"], storte)
            self.assertIn("window.__R.Iris.voci", guai[0])
        leggera = json.loads(json.dumps(buona))  # col Gear intero copiato dalla pagina la voce vale così com'è
        leggera["Iris"]["righe"], leggera["Iris"]["voci"] = {"via": [3], "piu": []}, vera["Iris"]["voci"]
        letture, guai, _ = gear.ricomponi(leggera, self.base, self.testi)
        self.assertEqual((guai, letture["Iris"]["voci"]), ([], vera["Iris"]["voci"]))

    def test_le_letture_vere_si_ricompongono_anche_a_righe(self):
        turni = sorted(f.stem for f in (gear.RADICE / "letture").glob("2026-12-2[678]_*.json"))
        memoria, a_righe, con, senza = {}, 0, 0, 0
        for k, (prima, turno) in enumerate(zip(turni, turni[1:])):
            base, vera = gear.carica(prima), gear.carica(turno)
            per_la_pagina = {"_base": prima, **{n: x[:3] for n, x in gear.impronte(base).items()}}
            leggera = json.loads(json.dumps(gear.compatta(vera, per_la_pagina, memoria)))
            letture, guai, _ = gear.ricomponi(leggera, base, gear.testi_dei_piani(turno, giorni=6))
            self.assertEqual([g for g in guai if "Gear" in g], [], turno)
            for n in ORDINE:
                self.assertEqual(letture[n]["voci"], vera[n]["voci"], (turno, n))
            if k:  # dal secondo giro la pagina ricorda il Gear salvato: nessun Gear esce più intero
                self.assertEqual([n for n in ORDINE if "voci" in leggera[n]], [], turno)
            a_righe += sum("righe" in leggera[n] for n in ORDINE)
            con += len(json.dumps(leggera))
            senza += len(json.dumps(gear.compatta(vera, per_la_pagina)))
        self.assertGreater(a_righe, 5)
        self.assertLess(con, 0.85 * senza)

    def test_la_pagina_e_python_fanno_lo_stesso_conto_delle_righe(self):
        testo = (gear.RADICE / "strumenti" / "sito.js").read_text(encoding="utf-8")
        for pezzo in (f"const CHIAVE_GEAR = '{gear.CHIAVE_GEAR}'", "o[n].righe = {via, piu:", "T[i + 1][j] >= T[i][j + 1]",
                      "N[n] = {a: nota || (cambiato ? null : s.voci), b: s.voci}"):
            self.assertIn(pezzo, testo)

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

    # --- dopo il terzo controllo di ChatGPT, 28 dicembre 2026 ---

    def test_una_lettura_leggera_senza_intestazioni_non_passa(self):
        vera = self.lettura()
        leggera = json.loads(json.dumps(gear.compatta(vera, self.per_la_pagina)))
        for n in ORDINE:
            leggera[n]["i"] = None                           # perse tutte nel passaggio dalla pagina al file
        _, guai, _ = gear.ricomponi(leggera, self.base, self.testi, "2026-12-28_18")
        self.assertEqual(len(guai), len(ORDINE))
        self.assertIn("Vera: manca l'intestazione della cronaca", guai[0])
        intera = self.lettura()
        intera["Nyx"]["intestazione"] = None
        intera["Iris"]["intestazione"] = intera["Vera"]["intestazione"]
        intera["Gromm"]["intestazione"] = "Dec 28, 2026 · Evening\n\nGromm Cognome has entered evening phase\n\n12m ago"
        errori, avvisi = gear.controlla(intera, turno="2026-12-28_18")
        self.assertEqual(sorted(e.split(":")[0] for e in errori), ["Iris", "Nyx"])
        self.assertEqual(avvisi, ["Gromm: la cronaca non porta un ordine girato"])   # un turno senza istruzioni non ferma il giro
        leggera = json.loads(json.dumps(gear.compatta(intera, self.per_la_pagina)))
        _, guai, avvisi = gear.ricomponi(leggera, self.base, self.testi, "2026-12-28_18")
        self.assertEqual(([g.split(":")[0] for g in guai], avvisi), (["Nyx"], ["Gromm: la cronaca non porta un ordine girato"]))

    def test_due_caselle_scambiate_si_dicono(self):
        dei_piani = [dict(testo=t, chi=n, turno="2026-12-28_22", vecchio=False) for n, t in self.ORDINI.items()]
        dei_piani += [dict(testo=f"Sleep, {n}.", chi=n, turno="2026-12-29_02", vecchio=False) for n in ORDINE]
        dei_piani += [dict(testo=f"Morning work of {n}.", chi=n, turno="2026-12-29_06", vecchio=False) for n in ORDINE]
        giusta = self.lettura(turno="Dec 28, 2026 · Midnight")
        for n in ORDINE:
            giusta[n]["prima"], giusta[n]["seconda"] = f"Sleep, {n}.", f"Morning work of {n}."
        storta = json.loads(json.dumps(giusta))
        storta["Nyx"]["prima"], storta["Nyx"]["seconda"] = giusta["Nyx"]["seconda"], giusta["Nyx"]["prima"]
        leggi = lambda vera: gear.ricomponi(json.loads(json.dumps(gear.compatta(vera, self.per_la_pagina))), self.base, dei_piani, "2026-12-28_22")
        self.assertEqual(leggi(giusta)[1:], ([], []))
        letture, guai, avvisi = leggi(storta)
        self.assertEqual((guai, letture), ([], storta))
        self.assertEqual(avvisi, ["Nyx: la prima casella è un suo ordine, ma scritto per 2026-12-29_06, non per 2026-12-29_02",
                                  "Nyx: la seconda casella è un suo ordine, ma scritto per 2026-12-29_02, non per 2026-12-29_06"])
        # al giro del Pre-dawn il Morning è al suo posto nella prima casella
        dopo = self.lettura(turno="Dec 29, 2026 · Pre-dawn")
        for n in ORDINE:
            dopo[n]["prima"] = f"Morning work of {n}."
            dopo[n]["intestazione"] = dopo[n]["intestazione"].replace(self.ORDINI[n], f"Sleep, {n}.")
        self.assertEqual(gear.ricomponi(json.loads(json.dumps(gear.compatta(dopo, self.per_la_pagina))), self.base, dei_piani, "2026-12-29_02")[1:], ([], []))

    def test_la_seconda_impronta_fa_lo_stesso_conto_della_pagina(self):
        # i numeri sono quelli che dà window.__hf in un browser (node, 28 dicembre 2026)
        for testo, atteso in (("", 2166136261), ("Aa", 1272271447), ("BB", 517823045), ("Sleep until dawn.", 4099161692), ("perché 😀 è così", 2077235404)):
            self.assertEqual(gear.hf(testo), atteso, testo)
        self.assertEqual(gear.impronta_testo("😀")[1], 2)     # la lunghezza si conta in unità UTF-16, come nella pagina
        js = (gear.RADICE / "strumenti" / "sito.js").read_text(encoding="utf-8")
        self.assertIn("window.__hf = ", js)
        self.assertIn("[window.__hh(t), t.length, window.__hf(t)]", js)

    def test_in_sito_js_niente_va_su_piu_righe(self):
        vera = gear.RADICE
        with tempfile.TemporaryDirectory() as d:
            (Path(d) / "strumenti").mkdir()
            testo = (vera / "strumenti" / "sito.js").read_text(encoding="utf-8")
            try:
                gear.RADICE = Path(d)
                for guasto in ("const a = `prima riga\n// questa sparirebbe\nultima`;\n", "/* un commento\nsu due righe */\n"):
                    (Path(d) / "strumenti" / "sito.js").write_text(testo + guasto, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "più righe"):
                        gear.programma_del_sito()
                (Path(d) / "strumenti" / "sito.js").write_text(testo.replace("\n", "\r\n"), encoding="utf-8", newline="")
                a_capo_di_windows = gear.impronta_del_sito()
            finally:
                gear.RADICE = vera
        self.assertEqual(a_capo_di_windows, gear.impronta_del_sito())      # il file può arrivare coi fine riga di Windows
        self.assertIn(".replace(/\\r\\n?/g, '\\n')", gear.sito_intero())      # e così il testo incollato nella pagina


if __name__ == "__main__":
    unittest.main()
