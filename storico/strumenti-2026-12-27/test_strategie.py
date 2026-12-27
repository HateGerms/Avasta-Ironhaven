"""Scenari fittizi tratti dai casi di Ironhaven. Nessun ordine va al gioco."""
from copy import deepcopy
from contextlib import redirect_stdout
import io
import unittest
from unittest.mock import patch

from supporto_scala import prepara_scala, letti
from mandato import assegna, obbligatorie, obiettivi as voci, raccogli

from check import CASA, ORDINE
from giro import apri_revisione, crea, obiettivi, ricarica
from strategie import indice, integra, prepara, valida


class Strategie(unittest.TestCase):
    def setUp(self):
        prepara_scala(self)
        self.documenti = ("**Priorità** · Riempire la dispensa",
                          "| Cosa | Quando |\n|---|---|\n| Mantelli | Dopo la concia |")
        documenti = patch("mandato._documenti", return_value=self.documenti)
        self.archivio = documenti.start()
        self.addCleanup(documenti.stop)
        self.decisioni = {"P": ["Vera", 1, "baskets"], "A01": ["attesa", "Aron deve terminare la concia"]}
        self.mandato = assegna(raccogli([], []), self.decisioni)
        self.turno = "2026-12-24_06"
        self.orig = {n: ["", ""] for n in ORDINE}
        self.zone = dict.fromkeys(ORDINE, CASA)
        self.testi = {n: "At the pantry sort the dried fruit and fill as many baskets as you can."
                      for n in ORDINE}
        self.testi["Vera"] = ("Have Kacia, Arzazi and Aron fill baskets with fruit. "
                              "Build as many shelves as you can for the pantry from spare wood.")
        self.testi["Julia"] = "Have Lollino and Fabbro sort the dried fruit. Fill as many baskets as you can."
        self.s = {n: {"attivita": ["produzione"], "scelta": f"{n} ha già le ceste sul posto",
                      "riscontro": "Frutta divisa nelle ceste"} for n in ORDINE}
        for n in ("Vera", "Julia"):
            self.s[n]["attivita"].append("delega")
        self.testi["Durin"] = ("With your structural intuition read the stone in the deep secondary tubes for "
                               "the richest veins you can find of gold and native platinum, in that order, "
                               "marking each with a chalk sign. Gather separate samples from the marked veins all shift.")
        self.s["Durin"] = {"attivita": ["rilievo"], "scelta": "D1 e precedente del 16 novembre, un solo nano",
                           "riscontro": "Segni separati per inviare il carro dopo la conferma",
                           "rilievo": {"luogo": "deep secondary tubes", "minerali": ["gold", "native platinum"],
                                       "estrattore": "Drogath"}}
        for voce in self.s.values():
            voce["progetti"] = {}
        self.b = dict(testi=self.testi, strategie=self.s)

    def piano(self, blocchi=None):
        lettura = {n: dict(nome=n, turno=self.turno, completo=True, voci=["Basket"]) for n in ORDINE}
        with redirect_stdout(io.StringIO()):
            return crea(self.turno, self.orig, blocchi or [self.b], self.zone, lettura, deepcopy(lettura),
                        mandato=self.mandato, riletti=letti())

    def test_fonti_prima_del_testo(self):
        fonti = prepara(self.s)
        self.assertIn("E15", fonti["Durin"]["rilievo"])
        self.assertIn("E16", fonti["Julia"]["delega"])
        self.assertIn("I14", fonti["Julia"]["produzione"])
        self.assertIn("E40", indice()["esplorazione"])
        self.assertIn("scala", indice()["tecnologia"])

    def riesame(self):
        return apri_revisione(self.turno, self.orig, [self.b], self.mandato)

    def test_riordino_anche_con_delega_e_ripiego(self):
        self.testi["Aeryth"] = ("Through the speaking tube have Arzazi twist dry cord at his gate post. "
                                "At the bench set the existing insulated copper leads apart in matched pairs "
                                "if they are ready, otherwise sort the ceramic spacers into matched sets.")
        with self.assertRaises(ValueError) as err:
            self.riesame()
        self.assertIn("Aeryth: solo riordino", str(err.exception))
        self.assertIn("Aeryth: ripiego", str(err.exception))
        self.testi["Aeryth"] = "At the upper forge terrace sort the test leads by size."
        with self.assertRaisesRegex(ValueError, "solo riordino"):
            self.riesame()

    def test_ripiego_valutato_separatamente(self):
        for ripiego in ("prepare hardwood winding reels and set them beside the bench for the next run",
                        "wait at the table", "sort the spare tools", "clean the workbench"):
            self.testi["Julia"] = f"If ready stock is available draw copper wire, otherwise {ripiego}."
            with self.subTest(ripiego=ripiego), self.assertRaisesRegex(ValueError, "Julia: ripiego"):
                self.riesame()
        self.testi["Julia"] = "If stock is ready draw wire. If it is late sort the tools."
        self.s["Julia"].update(attivita=["attesa"], prova="stock is ready", ripiego="sort the tools")
        with self.assertRaisesRegex(ValueError, "Julia: ripiego"):
            self.riesame()

    def test_risultato_con_faccenda_o_sonno_e_ripiego_produttivo(self):
        self.testi["Aeryth"] = "Sort the spacers by size. Assemble the insulated switch and test it."
        self.testi["Julia"] = "If ready stock is available draw wire, otherwise cut and test two new reels."
        self.testi["Nymeris"] = "Put away your tools and sleep until dawn."
        self.testi["Vera"] = "Have Kacia sort the fruit while you assemble the new shelves and sort the pegs."
        self.testi["Drogath"] = "Haul the new bricks and stack each sort on its own rack."
        self.testi["Gromm"] = "Carry the new coolant trough and fit its new supports."
        self.riesame()

    def test_sostegni_rinforzati_e_ripetizione_con_nuovo_fatto(self):
        self.testi["Varrik"] = "At the dry trough guide Gromm in seating the reinforced supports."
        self.testi["Gromm"] = "Steady the empty trough and seat the supports on the pad."
        self.testi["Iris"] = "Repeat the already completed assembly."
        for n in ("Varrik", "Gromm", "Iris"):
            self.s[n]["ripresa"] = "N01"
        self.mandato["fonti"]["N01"] = "Iris reports a cracked joint in the assembly."
        with self.assertRaises(ValueError) as err:
            self.riesame()
        for n in ("Varrik", "Gromm"):
            self.assertIn(f"{n}: sostegni", str(err.exception))
            self.s[n]["ripresa"] = "N02"
        del self.s["Iris"]["ripresa"]
        self.mandato["fonti"]["N02"] = "Varrik reports that the zinc trough has shifted."
        with self.assertRaisesRegex(ValueError, "Iris: lavoro già documentato"):
            self.riesame()
        self.s["Iris"]["ripresa"] = "N01"
        self.riesame()

    def test_testo_preservato_e_testo_comune(self):
        t = "Sort the spare tools by size."
        self.testi["Nyx"] = t
        self.orig["Nyx"][0] = t
        self.riesame()
        del self.testi["Nyx"], self.testi["Aeryth"]
        self.testi["Nyx+Aeryth"] = t
        with self.assertRaisesRegex(ValueError, "Aeryth: solo riordino") as err:
            self.riesame()
        self.assertNotIn("Nyx", str(err.exception))

    def test_oro_e_platino_in_un_rilievo(self):
        piano = self.piano()
        self.assertEqual(piano["dopo"]["Durin"], [self.testi["Durin"], ""])
        r = piano["strategie"]["2026-12-24_10"]["Durin"]["rilievo"]
        self.assertEqual(r["estrattore"], "Drogath")
        self.assertEqual(r["minerali"], ["gold", "native platinum"])
        self.assertNotIn("platinum", piano["dopo"]["Drogath"][0])
        self.s["Durin"]["rilievo"]["minerali"].clear()
        self.assertEqual(len(r["minerali"]), 2)

    def test_rilievo_incompleto_anche_con_testo_formalmente_valido(self):
        base = self.testi["Durin"]
        for prima, dopo in (("gold and ", ""), (" and native platinum", ""),
                            ("gold and native platinum", "native platinum and gold"),
                            ("deep secondary tubes", "forge"), ("structural intuition", "patience"),
                            ("marking each with a chalk sign", "carrying your chalk"),
                            ("marking each with a chalk sign", "marking only one with chalk"),
                            ("marking each with a chalk sign", "marking each without chalk")):
            with self.subTest(dopo=dopo), self.assertRaisesRegex(ValueError, "E15"):
                self.testi["Durin"] = base.replace(prima, dopo)
                self.piano()

    def test_scavo_senza_riferimento_precedente(self):
        self.testi["Drogath"] = "Dig the gold ore where Durin will mark the veins with chalk."
        with self.assertRaisesRegex(ValueError, "E14"):
            self.piano()

    def test_ricerca_con_gesso_soltanto_in_inventario(self):
        self.testi["Durin"] = self.testi["Durin"].replace(
            "marking each with a chalk sign", "carrying your chalk and studying each old sign")
        with self.assertRaisesRegex(ValueError, "E15"):
            self.piano()

    def test_senza_estrazione_successiva(self):
        del self.s["Durin"]["rilievo"]["estrattore"]
        with self.assertRaisesRegex(ValueError, "scavo successivo"):
            self.piano()

    def test_rilievo_senza_etichetta(self):
        self.s["Durin"] = deepcopy(self.s["Baldrik"])
        with self.assertRaisesRegex(ValueError, "E15"):
            self.piano()

    def test_stesso_posto_due_nani(self):
        self.s["Baldrik"] = deepcopy(self.s["Durin"])
        self.s["Durin"]["rilievo"]["minerali"] = ["gold"]
        self.s["Baldrik"]["rilievo"]["minerali"] = ["native platinum"]
        with self.assertRaisesRegex(ValueError, "unire"):
            prepara(self.s)
        self.s["Baldrik"]["rilievo"]["luogo"] = "old chromitite gallery"
        self.assertIn("rilievo", prepara(self.s)["Baldrik"])

    def test_giacimento_noto_indipendente(self):
        self.s["Durin"]["rilievo"]["minerali"] = ["gold"]
        self.testi["Durin"] = self.testi["Durin"].replace(" and native platinum, in that order", "")
        self.testi["Drogath"] = ("With your great troll strength dig native platinum at the old chalk marks "
                                  "with your steel pick. Load your ore wagon and haul as much as you can "
                                  "to the upper forge terrace.")
        self.s["Drogath"] = dict(progetti={}, attivita=["scavo"], scelta="Filone noto, carro disponibile",
                                 riscontro="Carico sulla terrazza", riferimento="old chalk marks",
                                 fonte="Segni già confermati nel turno simulato precedente")
        self.assertEqual(self.piano()["dopo"]["Drogath"][0], self.testi["Drogath"])
        del self.s["Drogath"]["fonte"]
        with self.assertRaisesRegex(ValueError, "E14"):
            self.piano()

    def test_micrometro_criterio_omesso(self):
        prova = "three consecutive readings agree"
        self.s["Iris"] = dict(progetti={}, attivita=["precisione", "misura"], scelta="Precisione elfica sulla stessa barra",
                              riscontro="Ripetibilità per confrontare i pezzi", prova=prova)
        self.testi["Iris"] = ("With your elven precision turn the thimble on the micrometer until "
                              "three consecutive readings agree on the same steel bar. Sort the finished gauges "
                              "on the bench. Then fit as many of the remaining handles as you can.")
        self.piano()
        self.testi["Iris"] = self.testi["Iris"].replace(prova, "the tool works")
        with self.assertRaisesRegex(ValueError, "Iris"):
            self.piano()

    def test_attesa_con_alternativa(self):
        self.s["Iris"] = dict(progetti={}, attivita=["attesa"], scelta="Il pezzo potrebbe ancora essere umido",
                              riscontro="Tavola pronta oppure telai finiti", prova="check the board",
                              ripiego="sort the frames")
        self.testi["Iris"] = "Check the board. If dry fit it, otherwise sort the frames."
        valida(self.b)
        self.testi["Iris"] = "Check the board. If dry fit it."
        with self.assertRaisesRegex(ValueError, "E17"):
            valida(self.b)

    def test_nessuna_revisione_o_vuota(self):
        for campo in ("attivita", "scelta", "riscontro"):
            with self.subTest(campo=campo), self.assertRaises(ValueError):
                b = deepcopy(self.b)
                b["strategie"]["Iris"][campo] = ""
                self.piano([b])
        with self.assertRaisesRegex(ValueError, "revisione"):
            self.piano([{"testi": self.testi}])

    def test_viaggio_una_scheda_per_destinatario(self):
        self.testi["Vera+Nyx"] = self.testi.pop("Vera")
        del self.testi["Nyx"]
        self.s["Vera"]["attivita"] = self.s["Nyx"]["attivita"] = ["viaggio"]
        self.assertEqual(len(valida(self.b)), 11)
        del self.s["Nyx"]
        with self.assertRaisesRegex(ValueError, "undici"):
            valida(self.b)

    def test_revisione_anche_per_la_riserva(self):
        self.turno = "2026-12-24_22"
        prepara_scala(self, self.turno)
        pre = deepcopy(self.b)
        mattina = deepcopy(self.b)
        for n in ORDINE:
            k = mattina if n == "Nyx" else pre
            k["testi"][n] = "Fold your blanket. Then sleep until " + ("noon." if n == "Nyx" else "dawn.")
            k["strategie"][n] = dict(progetti={}, attivita=["riposo"], scelta="Fase della razza", riscontro="Riposo")
            mattina["strategie"][n]["attivita"].append("riserva")
        self.mandato = assegna(raccogli([], []), dict(self.decisioni, P=["Vera", 2, "baskets"]))
        p = self.piano([pre, mattina])
        self.assertEqual(list(p["strategie"]), obiettivi(self.turno))
        del mattina["strategie"]["Iris"]
        with self.assertRaisesRegex(ValueError, "2026-12-25_06"):
            self.piano([pre, mattina])

    def test_scelta_e_testo_rimangono_separati(self):
        originale = self.testi["Durin"]
        self.orig["Durin"][0] = originale
        self.s["Durin"]["riscontro"] = "Riesame del testo identico già confermato"
        p = self.piano()
        self.assertEqual(p["prima"]["Durin"], p["dopo"]["Durin"])
        self.assertNotIn("Riesame", p["dopo"]["Durin"][0])

    def test_piano_storico_senza_revisione(self):
        p = self.piano()
        lettura = {n: dict(nome=n, turno=self.turno, completo=True, voci=["Basket"]) for n in ORDINE}
        del p["mandato"]
        with self.assertRaisesRegex(ValueError, "Mandato"):
            ricarica(p, "b"*40, None, letture=(lettura, deepcopy(lettura)))
        del p["scala"]
        p["versione"] = 2
        self.assertEqual(ricarica(p, "b"*40, None, letture=(lettura, deepcopy(lettura))), p)
        del p["strategie"]
        with self.assertRaisesRegex(ValueError, "strategica"):
            ricarica(p, "b"*40, None, letture=(lettura, deepcopy(lettura)))
        p["versione"] = 1
        self.assertEqual(ricarica(p, "b"*40, None, letture=(lettura, deepcopy(lettura))), p)

    def test_platino_omesso_sia_dalla_strategia_sia_dal_testo(self):
        fonti = raccogli(["Cerca oro e platino"], [])
        self.assertEqual(set(voci(fonti)), {"P", "A01", "R01.oro", "R01.platino"})
        decisioni = {**self.decisioni, "R01.oro": ["Durin", 1, "gold"]}
        with self.assertRaisesRegex(ValueError, "R01.platino"):
            assegna(fonti, decisioni)
        decisioni["R01.platino"] = ["Durin", 1, "native platinum"]
        self.mandato = assegna(fonti, decisioni)
        self.assertEqual(self.piano()["mandato"]["fonti"]["R01"], "Cerca oro e platino")
        self.s["Durin"]["rilievo"]["minerali"] = ["gold"]
        with self.assertRaisesRegex(ValueError, "platino.*rilievo"):
            self.piano()
        self.testi["Durin"] = self.testi["Durin"].replace(" and native platinum, in that order", "")
        with self.assertRaisesRegex(ValueError, "R01.platino"):
            self.piano()
        self.mandato["decisioni"]["R01.platino"] = ["Durin", 1, "gold"]
        with self.assertRaisesRegex(ValueError, "R01.platino"):
            self.piano()

    def test_non_ordinare_un_vincolo(self):
        fonti = raccogli(["Cerca oro ma non platino"], [])
        self.s["Durin"]["rilievo"]["minerali"] = ["gold"]
        self.testi["Durin"] = self.testi["Durin"].replace(" and native platinum, in that order", "")
        self.mandato = assegna(fonti, {**self.decisioni, "R01.oro": ["Durin", 1, "gold"],
                                      "R01.platino": ["vincolo", "Escluso da Davide nella richiesta R01"]})
        self.assertNotIn("platinum", self.piano()["dopo"]["Durin"][0])

    def test_officina_e_divisione_fra_personaggi(self):
        fonti = raccogli(["Controlla gru e cavo"], [])
        self.mandato = assegna(fonti, {**self.decisioni, "R01.gru": ["Iris", 1, "crane"],
                                      "R01.cavo": ["Baldrik", 1, "cable"]})
        self.testi["Iris"] = "Inspect the crane and the cable. Sort as many tools as you can."
        with self.assertRaisesRegex(ValueError, "cavo.*Baldrik"):
            self.piano()
        self.testi["Iris"] = self.testi["Iris"].replace(" and the cable", "")
        self.testi["Baldrik"] = "Inspect the cable. Sort as many tools as you can."
        self.piano()

    def test_termini_interi_e_novita(self):
        fonti = raccogli(["Concludi il lavoro", "Store gold and platinum"], ["Aeryth, the cart is ready"])
        self.assertEqual(set(voci(fonti)), {"P", "A01", "R01", "R02.oro", "R02.platino", "N01"})
        with self.assertRaisesRegex(ValueError, "N01"):
            assegna(fonti, self.decisioni)

    def test_attese_e_richiami(self):
        self.archivio.return_value = (self.documenti[0], self.documenti[1] +
                                      "\n\n## Ricordi\n| Cosa | Chi | Prossima |\n|---|---|---|\n| Lupo | Vera | Oggi |")
        fonti = raccogli([], [])
        self.assertIn("Lupo", fonti["A02"])
        # Transizione: senza classificazione delle scadenze ogni riga resta da decidere.
        with self.assertRaisesRegex(ValueError, "A02"):
            assegna(fonti, self.decisioni)
        with self.assertRaisesRegex(ValueError, "A02"):
            assegna(fonti, dict(self.decisioni, A02=["attesa", "ok"]))
        with self.assertRaisesRegex(ValueError, "Fonti cambiate"):
            self.piano()

    def classifica(self, *righe):
        self.archivio.return_value = (self.documenti[0], "<!--scadenze-marcate-->\n| Cosa | Quando |\n|---|---|\n"
                                      + "\n".join(righe))
        return raccogli([], [])

    def test_righe_facoltative_dopo_la_classificazione(self):
        fonti = self.classifica("| Mantelli | Dopo la concia |", "| Lupo | Al Noon del 25 controllato |")
        self.mandato = assegna(fonti, {"P": ["Vera", 1, "baskets"]})
        p = self.piano()
        self.assertEqual(set(p["mandato"]["fonti"]), {"P"})
        self.assertRegex(p["mandato"]["attese"], "^[0-9a-f]{40}$")
        with self.assertRaisesRegex(ValueError, "A07"):
            assegna(fonti, {"P": ["Vera", 1, "baskets"], "A07": ["attesa", "Riga che non esiste nelle attese"]})
        with self.assertRaisesRegex(ValueError, "N01"):
            assegna(raccogli([], ["Vera, the pantry is full"]), {"P": ["Vera", 1, "baskets"]})
        self.mandato["attese"] = "0" * 40
        with self.assertRaisesRegex(ValueError, "Fonti cambiate"):
            self.piano()

    def test_marcatori_delle_scadenze(self):
        fonti = self.classifica("| Mantelli | Dopo la concia |",
                                "| Rapporto di Aron | Ogni sera [ogni Midnight] |",
                                "| Lupo | Al Noon del 25 controllato, poi alla Midnight |",
                                "| Cancelli | [ogni giro] |",
                                "| Consegna a Iris | [scade 2026-12-24_10] |")
        # Dall'Evening la destinazione è la Midnight: rapporto di Aron obbligatorio, data storica no.
        self.assertEqual(obbligatorie(fonti, ["2026-12-24_22"]), {"A02", "A04", "A05"})
        self.assertEqual(obbligatorie(fonti, ["2026-12-24_10"]), {"A04", "A05"})
        self.assertEqual(obbligatorie(fonti, ["2026-12-24_06"]), {"A04"})
        decise = {"P": ["attesa", "Priorità rivista per la notte"], "A04": ["vincolo", "Cancelli chiusi da Arzazi"],
                  "A05": ["attesa", "Consegna dopo il rientro di Iris"]}
        with self.assertRaisesRegex(ValueError, "obbligatorie senza decisione: A02"):
            assegna(fonti, decise, destinazioni=["2026-12-24_22"])
        decise["A02"] = ["attesa", "Julia chiede il rapporto alla Midnight"]
        self.assertEqual(set(assegna(fonti, decise, destinazioni=["2026-12-24_22"])["fonti"]),
                         {"P", "A02", "A04", "A05"})

    def test_piano_salvato_prima_dell_alleggerimento(self):
        p = self.piano()
        lettura = {n: dict(nome=n, turno=self.turno, completo=True, voci=["Basket"]) for n in ORDINE}
        del p["mandato"]["attese"]
        self.assertEqual(ricarica(p, "b"*40, None, letture=(lettura, deepcopy(lettura))), p)
        p["mandato"]["attese"] = "non è uno sha"
        with self.assertRaisesRegex(ValueError, "SHA"):
            ricarica(p, "b"*40, None, letture=(lettura, deepcopy(lettura)))

    def test_dati_incompleti(self):
        for arg in ((None, []), ([""], []), ([], None)):
            with self.assertRaises(ValueError):
                raccogli(*arg)
        for stato, attese in (("", self.documenti[1]), (self.documenti[0], ""),
                              (self.documenti[0], self.documenti[1] + "\n| incompleta |")):
            self.archivio.return_value = stato, attese
            with self.assertRaises(ValueError):
                raccogli([], [])

    def test_mandato_necessario_e_casella_corretta(self):
        self.mandato["decisioni"]["P"][1] = 2
        with self.assertRaisesRegex(ValueError, "casella fuori"):
            self.piano()
        self.mandato = None
        with self.assertRaisesRegex(ValueError, "Mandato"):
            self.piano()

    def test_ripresa_indipendente_dallo_stato_successivo(self):
        p = self.piano()
        self.archivio.side_effect = AssertionError("In ripresa il piano è congelato")
        lettura = {n: dict(nome=n, turno=self.turno, completo=True, voci=["Basket"]) for n in ORDINE}
        self.assertEqual(ricarica(p, "b"*40, None, letture=(lettura, deepcopy(lettura))), p)

    def test_lezione_con_due_fonti(self):
        base = {"misura": "E45"}
        riga = "| misura | Rileggere la scala | registri/2026-12-24_02.md · Esempio | Davide 2026-12-24 |"
        self.assertIn("scala", integra(base, riga)["misura"])
        self.assertEqual(base["misura"], "E45")
        for t in (riga.replace("registri/", ""), riga.replace("Davide", "?"), riga+"\n"+riga):
            with self.assertRaises(ValueError):
                integra(base, t)


if __name__ == "__main__":
    unittest.main()
