"""Simulazioni isolate per la revisione e il bilancio. Nessun accesso alla rete."""
from copy import deepcopy
import json
import unittest
from unittest.mock import patch

import efficienza as e
import giro
import scala
import test_giro
from check import ORDINE
from mandato import _sha
from supporto_scala import letti, prepara_scala


def lavoro(k, risultato, classe="produzione", impegno="normale", **altri):
    return dict(id=k, risultato=risultato, fonte="P", classe=classe, impegno=impegno, **altri)


class TestPriorita(unittest.TestCase):
    def setUp(self):
        self.fonti = {"P": "Riavviare il lavoro al telaio"}
        self.coda = e.ordina(self.fonti, [
            lavoro("tela", "Tessere un altro mantello", richiede=["filo"]),
            lavoro("custodia", "Creare la custodia del pulsante", "accessorio"),
            lavoro("filo", "Produrre filato per il telaio", "sblocco"),
            lavoro("corda", "Tagliare corda per le reti"),
            lavoro("telo", "Ripiegare il telo del banco", "produzione", "breve")])
        self.s = dict(attivita=["produzione"], lavoro="custodia", azione="make the guard")

    def test_sblocco_prima_del_pezzo_accessorio(self):
        self.assertEqual(self.coda[0]["id"], "filo")
        self.assertEqual(self.coda[-1]["id"], "custodia")
        t = "Make the guard at the bench."
        altra = e.confronto(self.coda, "Varrik", self.s, t)
        self.assertEqual(altra["id"], "filo")
        self.assertEqual(list(e.segnali(t, self.s, "", self.coda[-1], altra)),
                         ["accessorio", "priorità superata"])
        self.s["esclusi"] = {"filo": "La macchina richiede già due addetti"}
        self.assertEqual(e.confronto(self.coda, "Varrik", self.s, t)["id"], "corda")
        self.s["esclusi"]["filo"] = "Va bene"
        with self.assertRaisesRegex(ValueError, "esclusioni"):
            e.confronto(self.coda, "Varrik", self.s, t)

    def test_concluso_e_prerequisito_assente(self):
        t = "Make the guard."
        with self.assertRaisesRegex(ValueError, "prerequisiti"):
            e.confronto(self.coda, "Varrik", dict(self.s, lavoro="tela"), t)
        self.coda[0]["stato"] = "chiuso"
        with self.assertRaisesRegex(ValueError, "concluso"):
            e.confronto(self.coda, "Varrik", dict(self.s, lavoro="filo"), t)
        self.assertEqual(e.confronto(self.coda, "Varrik", self.s, t)["id"], "tela")
        self.coda[0]["stato"] = "bloccato"
        self.assertEqual(e.confronto(self.coda, "Varrik", self.s, t)["id"], "corda")

    def test_gromm_nessun_terzo_viaggio_prima_del_sonno(self):
        coda = [lavoro("viaggio", "Fare il terzo viaggio col Brak", "sblocco", "breve"),
                lavoro("sonno", "Recuperare le forze dormendo", "vincolo", "breve", requisiti=["riposo"])]
        s = dict(attivita=["riposo"], lavoro="sonno", azione="sleep until midnight")
        t = "Sleep until midnight."
        self.assertEqual(e.confronto(coda + self.coda, "Gromm", s, t)["id"], "telo")
        with self.assertRaisesRegex(ValueError, "riposo"):
            e.confronto(coda, "Gromm", dict(s, lavoro="viaggio"), t)

    def test_limiti_personali_anche_per_alternative(self):
        coda = [lavoro("carico", "Spostare i carichi pesanti", impegno="pesante"),
                lavoro("fine", "Costruire uno strumento di precisione", requisiti=["precisione"])]
        for n in ("Nyx", "Aeryth", "Iris", "Nymeris"):
            self.assertEqual(e.confronto(coda + self.coda, n, self.s, "Make the guard.")["id"], "fine")
        s = dict(self.s, limite="leggero", lavoro="telo")
        self.assertIsNone(e.confronto(coda + self.coda, "Gromm", s, "Invariato", True))
        self.assertEqual(e.confronto(coda[1:] + self.coda, "Drogath", self.s, "Make the guard.")["id"], "filo")

    def test_nyx_telaio_filatoio_e_prova_a_mano(self):
        for t in ("Spin as much even fine yarn by hand as you can.", "Spin fine yarn at the loom."):
            self.assertIn("manuale", e.segnali(t, self.s, "", self.coda[0], None))
        for t in ("Use the upright loom to weave cloth.", "Use the spinning wheel to spin fine yarn.",
                  "Turn the wheel by hand to test it.", "Have Fabbro make a toolbox for Aron. Fit the frame."):
            self.assertEqual(list(e.segnali(t, self.s, "", self.coda[0], None)), [])

    def test_pezzo_gia_fatto_e_accessorio(self):
        for t, codice in (("Make a masterwork protective guard to that outline.", "accessorio"),
                          ("Refit the already reinforced frame.", "già fatto")):
            self.assertIn(codice, e.segnali(t, self.s, "", self.coda[0], None))

    def test_julia_ripiego_ripetuto_anche_con_parole_diverse(self):
        for t in ("Otherwise make clean bandages.", "Otherwise make more clean bandages from linen."):
            self.assertIn("ripiego ripetuto", e.segnali(t, self.s, "make clean bandages", self.coda[0], None))
        self.assertIn("necessità del ripiego", e.segnali(
            "Otherwise make clean bandages.", self.s, "weave cloth", self.coda[0], None))

    def test_cronologia_rettifiche_e_conferme(self):
        prepara_scala(self, e.DA)
        base = scala.RADICE / "piani"
        (base / "rettifiche").mkdir(parents=True)
        def salva(percorso, frase, padre=None):
            p = dict(turno="2026-12-26_14", destinazioni=[e.DA], dopo={"Julia": [frase]})
            if padre:
                p["rettifica"] = {"piano": padre}
            file = base / (percorso + ".json")
            file.write_text(json.dumps(p))
            sha = _sha(file.read_text())
            v = dict(turno=p["turno"], piano=sha, verificati=["Julia"])
            file.with_suffix(".verifiche.json").write_text(json.dumps(v))
            return sha
        a = salva("2026-12-26_14", "Otherwise make more rope.")
        b = salva("rettifiche/2026-12-26_14_z", "Otherwise weave more cloth.", a)
        salva("rettifiche/2026-12-26_14_a", "Otherwise make clean bandages.", b)
        self.assertEqual(e.precedenti(scala.RADICE, e.DA), {"Julia": "make clean bandages"})
        (base / "2026-12-26_14.json").write_text("{}")
        with self.assertRaisesRegex(ValueError, "Rileggere"):
            e.precedenti(scala.RADICE, e.DA)


class TestPiano(unittest.TestCase):
    def setUp(self):
        self.caso = c = test_giro.TestAvasta()
        self.addCleanup(c.doCleanups)
        c.setUp()
        prepara_scala(self, e.DA)
        self.b = c.blocco(c.testi)
        self.r = c.riesame(e.DA, c.orig, [self.b], c.mandato)
        self.b["critica"] = c.critica()
        self.d = giro.obiettivi(e.DA)[0]

    def crea(self):
        c = self.caso
        return giro.crea(e.DA, c.orig, [self.b], c.zone, *c.letture(e.DA),
                         mandato=c.mandato, riletti=letti(), riesame=self.r)

    def test_attivazione_senza_effetto_retroattivo(self):
        self.assertFalse(e.attiva("2026-12-26_14"))
        self.assertTrue(e.attiva("2026-12-26_14", rettifica=True))
        self.assertTrue(e.attiva(e.DA))
        del self.b["priorita"]
        with self.assertRaisesRegex(ValueError, "Bozza cambiata"):
            self.crea()

    def test_bozza_e_confronto_vincolati(self):
        p = self.crea()
        with patch("efficienza.precedenti", side_effect=AssertionError):
            giro.riprendi(p, deepcopy(p))
        self.r["confronti"][self.d]["Julia"]["alternativa"] = "Intrecciare corde al cancello"
        with self.assertRaisesRegex(ValueError, "prima alternativa"):
            self.crea()
        self.b["priorita"][0]["risultato"] = "Una nuova attività urgente"
        with self.assertRaisesRegex(ValueError, "Bozza cambiata"):
            self.crea()

    def test_verifica_in_ripresa_e_prima_dell_invio(self):
        p = self.crea()
        ora = self.caso.ora.replace(day=26, hour=18)
        c = self.caso
        with patch("efficienza.precedenti", side_effect=AssertionError):
            copia = giro.ricarica(giro.leggi(json.dumps(p)), "1"*40, None, letture=c.letture(e.DA))
            self.assertEqual(giro.prossima(copia, "Vera", c.orig["Vera"], e.DA, ora=ora)[0], 1)
            del copia["riesame"]["obiezioni"][self.d]["Iris"]
            with self.assertRaisesRegex(ValueError, "undici"):
                giro.prossima(copia, "Vera", c.orig["Vera"], e.DA, ora=ora)

    def test_chiusura_richiede_efficienza_anche_prima_del_morning(self):
        for f, testo in (("stato.md", "**Ultimo turno verificato** · " + e.DA),
                         ("attese.md", "**Aggiornate al turno " + e.DA + "**"),
                         ("allineamenti/aron.jsonl", json.dumps({"turno": e.DA}))):
            (scala.RADICE / f).write_text(testo)
        with self.assertRaisesRegex(ValueError, "efficienza"):
            scala.chiusura(e.DA)
        file = scala.RADICE / "registri" / (e.DA + ".md")
        file.write_text(file.read_text() + f"\n## Efficienza {e.DA}\n| Personaggio | Punti | Motivo |\n"
                        "| --- | --- | --- |\n"
                        + "".join(f"| {n} | ? | Manca il piano precedente |\n" for n in ORDINE))
        scala.chiusura(e.DA)

    def test_obiezione_richiesta_per_tutti(self):
        for n in ORDINE:
            voce = self.r["obiezioni"][self.d][n]
            prima = voce["contro"]
            voce["contro"] = "nessun rilievo su " + n
            with self.assertRaisesRegex(ValueError, "obiezione"):
                self.crea()
            voce["contro"] = prima

    def test_rilievo_senza_riscontro_e_casella_protetta(self):
        p = self.crea()
        d, n = self.d, "Julia"
        p["dopo"][n][0] += " Otherwise make clean bandages."
        storico = {n: "make clean bandages"}
        def verifica():
            e.verifica(p, storico)
        with self.assertRaisesRegex(ValueError, "conservare i rilievi"):
            verifica()
        rilievi = p["riesame"]["obiezioni"][d][n]["rilievi"]
        rilievi["ripiego ripetuto"] = ["P", "Controllare le scorte di frutta"]
        with self.assertRaisesRegex(ValueError, "ripiego ripetuto"):
            verifica()
        p["mandato"]["fonti"]["N01"] = "L'infermeria ha richiesto altre bende"
        rilievi["ripiego ripetuto"] = ["N01", "L'infermeria ha finito le garze"]
        with self.assertRaisesRegex(ValueError, "ripiego ripetuto"):
            verifica()
        rilievi["ripiego ripetuto"][1] = "ha richiesto altre bende"
        verifica()
        p["prima"][n][0] = p["dopo"][n][0]
        rilievi.clear()
        verifica()
