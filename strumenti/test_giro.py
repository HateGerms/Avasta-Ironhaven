"""Simulazioni in memoria. Nessuna chiamata al sito o a GitHub."""
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import datetime
import io
import json
import unittest
from unittest.mock import patch

from supporto_scala import prepara_scala, letti
from mandato import assegna, raccogli

from check import CASA, ORDINE, TURNI, check, espandi, stampa
from giro import (avanzamento, ricarica, DUBLINO, Conflitto, concluso, conferma, crea, leggi, obiettivi,
                  prossima, riprendi)


class TestAvasta(unittest.TestCase):
    def setUp(self):
        prepara_scala(self)
        fonti = ("**Priorità** · Controllare le scorte di frutta",
                 "| Cosa | Quando |\n|---|---|\n| Legna | Al rientro |")
        documenti = patch("mandato._documenti", return_value=fonti)
        documenti.start()
        self.addCleanup(documenti.stop)
        self.mandato = assegna(raccogli([], []), {
            "P": ["Iris", 1, "fruit"], "A01": ["attesa", "Alla fine del viaggio"]})
        self.log = io.StringIO()
        out = redirect_stdout(self.log)
        out.__enter__()
        self.addCleanup(out.__exit__, None, None, None)
        self.testi = {n: "At the pantry sort the dried fruit and fill as many baskets as you can." for n in ORDINE}
        self.testi["Vera"] = "Have Kacia, Arzazi and Aron fill baskets with fruit. Build as many shelves as you can for the pantry from spare wood."
        self.testi["Julia"] = "Have Lollino and Fabbro sort the dried fruit. Fill as many baskets as you can."
        self.gear = {n: ["Basket", "Apple"] for n in ORDINE}
        self.zone = dict.fromkeys(ORDINE, CASA)
        self.orig = {n: ["", ""] for n in ORDINE}
        self.ora = datetime(2026, 12, 24, 6, 35, tzinfo=DUBLINO)
        self.id = "2026-12-24_06"

    def controlla(self):
        return check(self.testi, "Noon", dove=self.zone, gear=self.gear)

    def letture(self, turno):
        serie = {n: dict(nome=n, turno=turno, completo=True, voci=v) for n,v in self.gear.items()}
        return serie, deepcopy(serie)

    @staticmethod
    def blocco(testi):
        schede = {}
        for n, t in testi.items():
            tipi = ["riposo"] if "sleep" in t else ["produzione"]
            if "Have " in t:
                tipi.append("delega")
            schede[n] = dict(attivita=tipi, progetti={}, scelta=f"{n} ha già gli oggetti per il compito",
                             riscontro="Coperta riposta e riposo" if "sleep" in t else "Ceste in dispensa")
        return {"testi": testi, "strategie": schede}

    def piano(self):
        return crea(self.id, self.orig, [self.blocco(self.testi)], self.zone, *self.letture(self.id),
                    mandato=self.mandato, riletti=letti())

    def notte(self):
        prepara_scala(self, "2026-12-24_22")
        pre = {n: "Fold your blanket. Then sleep until dawn." for n in ORDINE}
        pre["Nyx"] = self.testi["Nyx"]
        morn = dict(self.testi, Nyx="Fold your blanket. Then sleep until noon.")
        return crea("2026-12-24_22", self.orig, [self.blocco(pre), self.blocco(morn)], self.zone, *self.letture("2026-12-24_22"),
                    riletti=letti(), mandato=assegna(raccogli([], []), dict(self.mandato["decisioni"], P=["Iris", 2, "fruit"])))

    def test_giorno_nascosta_fino_alla_chiusura(self):
        self.orig = {n: ["", None] for n in ORDINE}
        p = self.piano()
        sito = deepcopy(self.orig)
        for n in ORDINE:
            self.assertIsNone(p["dopo"][n][1])
            self.assertEqual(prossima(p, n, sito[n], self.id, ora=self.ora), (1, self.testi[n]))
            sito[n] = [self.testi[n], None if n == "Nyx" else "Manuale"]
            p = conferma(p, n, sito[n], self.id, ora=self.ora)
        self.assertTrue(concluso(p, sito, self.id, ora=self.ora))
        self.assertIsNone(prossima(p, "Iris", [self.testi["Iris"], ""], self.id, ora=self.ora))

    def test_prima_obbligatoria_e_seconda_tipizzata(self):
        p = self.piano()
        for v in ([None, ""], ["", False], [""], []):
            with self.assertRaises(ValueError):
                prossima(p, "Nyx", v, self.id, ora=self.ora)

    def test_giorno_prima_manuale_con_seconda_nascosta(self):
        self.orig["Julia"] = ["", None]
        p = self.piano()
        with self.assertRaises(Conflitto):
            prossima(p, "Julia", ["Manuale", None], self.id, ora=self.ora)
        with self.assertRaises(Conflitto):
            conferma(p, "Julia", ["", None], self.id, ora=self.ora)

    def test_notte_riserva_rivelata_dopo_prima(self):
        self.orig["Nyx"] = ["", None]
        p = self.notte()
        ora = self.ora.replace(hour=23)
        def azione(valori):
            return prossima(p, "Nyx", valori, p["turno"], ora=ora)
        pre, mattino = p["dopo"]["Nyx"]
        self.assertEqual(azione(["", None]), (1, pre))
        self.assertEqual(azione([pre, ""]), (2, mattino))
        self.assertIsNone(azione([pre, mattino]))
        for valori in ([pre, None], [pre, "Manuale"], ["", "Manuale"]):
            with self.assertRaises(Conflitto):
                azione(valori)
        with self.assertRaises(Conflitto):
            conferma(p, "Nyx", [pre, None], p["turno"], ora=ora)
        p = conferma(p, "Nyx", [pre, mattino], p["turno"], ora=ora)
        with self.assertRaises(Conflitto):
            azione([pre, ""])
        with self.assertRaises(Conflitto):
            azione([pre, None])

    def test_notte_non_trattare_ignota_come_riserva_nostra(self):
        self.orig["Nyx"] = ["", None]
        p = self.notte()
        ora = self.ora.replace(hour=23)
        p = conferma(p, "Nyx", p["dopo"]["Nyx"], p["turno"], ora=ora)
        giorno = "2026-12-25_02"
        prepara_scala(self, giorno)
        prima = {n: [v[1], None] for n, v in p["dopo"].items()}
        testi = {n: v[0] for n, v in prima.items()}
        testi["Nyx"] = "Fix your blanket. Then sleep until noon."
        with self.assertRaises(Conflitto):
            crea(giorno, prima, [self.blocco(testi)], self.zone, *self.letture(giorno),
                 riserva=p, mandato=self.mandato, riletti=letti())

    def test_completo(self):
        self.assertTrue(self.controlla())
        self.assertEqual(self.log.getvalue().count("TUTTO OK"), 1)

    def test_ogni_assente_blocca(self):
        for n in ORDINE:
            with self.subTest(n=n):
                t = self.testi.pop(n)
                self.assertFalse(self.controlla())
                self.testi[n] = t
        self.assertNotIn("TUTTO OK", self.log.getvalue())

    def test_vuoto(self):
        self.testi.clear()
        self.assertFalse(self.controlla())

    def test_ordine_mancante(self):
        for t in (None, "", "   ", "!", "X" * 496, "A\nB", "A:B"):
            self.testi["Durin"] = t
            self.assertFalse(self.controlla())

    def test_gruppo(self):
        self.testi["Gromm / Drogath"] = self.testi.pop("Gromm")
        self.testi.pop("Drogath")
        self.assertTrue(self.controlla())
        self.assertEqual(list(espandi(self.testi)), ORDINE)

    def test_un_blocco(self):
        self.testi = {"+".join(ORDINE): self.testi["Vera"] + " " + self.testi["Julia"].split(".")[0] + "."}
        self.assertTrue(self.controlla(), self.log.getvalue())
        self.testi = {"+".join(ORDINE[:-1]): next(iter(self.testi.values()))}
        self.assertFalse(self.controlla())

    def test_duplicato_o_estraneo(self):
        for k in ("Vera+Durin", "Altro", "Vera+Vera"):
            self.testi[k] = self.testi["Iris"]
            self.assertFalse(self.controlla())
            del self.testi[k]

    def test_schede(self):
        for m in (self.gear, self.zone):
            for t in (None, "", 42, [None]):
                old = m["Iris"]
                m["Iris"] = t
                self.assertFalse(self.controlla())
                m["Iris"] = old
        self.gear["Iris"] = []
        self.assertTrue(self.controlla())
        del self.gear["Iris"]
        self.assertFalse(self.controlla())

    def test_delega(self):
        self.testi["Vera"] = self.testi["Durin"]
        self.assertFalse(self.controlla())

    def test_caselle(self):
        for t in TURNI:
            self.assertIn("casella 1", stampa(self.testi, t, 1))
        self.assertIn("casella 2", stampa(self.testi, "Morning", 2))
        for i in (0, 2, 3, 6, True, None):
            with self.assertRaises(ValueError):
                stampa(self.testi, "Noon", i)

    def test_fasi(self):
        for h, dest in zip(("02","06","10","14","18"), ("06","10","14","18","22")):
            self.assertEqual(obiettivi("2026-12-24_"+h), ["2026-12-24_"+dest])
        self.assertEqual(obiettivi("2026-12-31_22"), ["2027-01-01_02","2027-01-01_06"])
        with self.assertRaises(ValueError):
            obiettivi("2026-12-24_03")

    def test_json_duplicato(self):
        with self.assertRaises(ValueError):
            leggi('{"testi":{"Nyx":"A","Nyx":"B"}}')

    def test_meta_turno(self):
        p = self.piano()
        sito = deepcopy(self.orig)
        checkpoint = deepcopy(p)
        for n in ORDINE[:6]:
            sito[n][0] = self.testi[n]
            if n != ORDINE[5]:  # l'ultimo salvataggio non ha ancora ricevuto conferma
                checkpoint = conferma(checkpoint, n, sito[n], self.id, ora=self.ora)
        checkpoint = ricarica(p, "1"*40, leggi(json.dumps(avanzamento(checkpoint, "1"*40))), letture=self.letture(self.id))
        scritti = []
        for n in ORDINE:
            azione = prossima(checkpoint, n, sito[n], self.id, ora=self.ora)
            if azione:
                i, testo = azione
                sito[n][i-1] = testo
                scritti.append(n)
            checkpoint = conferma(checkpoint, n, sito[n], self.id, ora=self.ora)
        self.assertEqual(scritti, ORDINE[6:])
        self.assertTrue(concluso(checkpoint, sito, self.id, ora=self.ora))
        self.assertEqual(p["verificati"], [])
        self.assertTrue(all(prossima(checkpoint, n, sito[n], self.id, ora=self.ora) is None for n in ORDINE))

    def test_riserva(self):
        p = self.notte()
        self.assertEqual(sum(bool(t) for v in p["dopo"].values() for t in v), 22)
        ora = datetime(2026, 12, 24, 23, tzinfo=DUBLINO)
        t = p["dopo"]["Nyx"]
        self.assertEqual(prossima(p, "Nyx", [t[0], ""], p["turno"], ora=ora), (2, t[1]))
        with self.assertRaises(Conflitto):
            conferma(p, "Nyx", [t[0], ""], p["turno"], ora=ora)

    def test_riesame_delle_due(self):
        p = self.notte()
        ora = datetime(2026, 12, 24, 23, tzinfo=DUBLINO)
        mattina = {n: [v[1], ""] for n,v in p["dopo"].items()}
        testi = {n: v[0] for n,v in mattina.items()}
        testi["Durin"] = testi["Durin"].replace("fruit", "apples")
        def riesame():
            prepara_scala(self, "2026-12-25_02")
            return crea("2026-12-25_02", mattina, [self.blocco(testi)], self.zone, *self.letture("2026-12-25_02"), riserva=p,
                        mandato=self.mandato, riletti=letti())
        with self.assertRaises(Conflitto):
            riesame()
        prepara_scala(self, p["turno"])
        p = conferma(p, "Durin", p["dopo"]["Durin"], p["turno"], ora=ora)
        self.assertEqual(riesame()["dopo"]["Durin"][0], testi["Durin"])
        mattina["Durin"][0] = "Intervento di Davide"
        with self.assertRaises(Conflitto):
            riesame()

    def test_cronologia(self):
        p = self.piano()
        for id_sito, h in ((self.id, 10), (self.id, 5), ("2026-12-24_10", 7)):
            with self.assertRaises(Conflitto):
                prossima(p, "Julia", ["", ""], id_sito, ora=self.ora.replace(hour=h))

    def test_modifica_esterna(self):
        p = self.piano()
        for t in (["Utente", ""], ["", "Utente"]):
            with self.assertRaises(Conflitto):
                prossima(p, "Julia", t, self.id, ora=self.ora)
        p = conferma(p, "Julia", p["dopo"]["Julia"], self.id, ora=self.ora)
        with self.assertRaises(Conflitto):
            prossima(p, "Julia", ["",""], self.id, ora=self.ora)

    def test_ordine_esistente(self):
        self.orig["Vera"][0] = "Utente"
        with self.assertRaises(Conflitto):
            self.piano()
        self.orig["Vera"] = ["", "Manuale"]
        self.assertEqual(self.piano()["dopo"]["Vera"][1], "Manuale")

    def test_piano_alterato(self):
        p = self.piano()
        copia = deepcopy(p)
        copia["dopo"]["Durin"][0] = "Altro."
        with self.assertRaises(Conflitto):
            riprendi(p, copia)
        self.assertFalse(concluso(p, p["dopo"], self.id, ora=self.ora))

    def test_checkpoint_altrui(self):
        p = self.piano()
        self.assertEqual(p, ricarica(p, "1"*40, None, letture=self.letture(self.id)))
        stato = avanzamento(p, "1"*40)
        with self.assertRaises(Conflitto):
            ricarica(p, "2"*40, stato, letture=self.letture(self.id))
        with self.assertRaises(Conflitto):
            ricarica(p, "1"*40, dict(stato, turno="2025-11-10_02"), letture=self.letture(self.id))
        with self.assertRaises(ValueError):
            ricarica(p, "1"*40, dict(stato, verificati=["Vera","Vera"]), letture=self.letture(self.id))

    def test_riserva_obbligatoria(self):
        with self.assertRaises(ValueError):
            crea("2026-12-24_22", self.orig, [self.blocco(self.testi)], self.zone, *self.letture("2026-12-24_22"))

    def test_protezione_fascia_diurna(self):
        p = self.piano()
        p["dopo"]["Nyx"][1] = "Seconda casella."
        with self.assertRaises(Conflitto):
            prossima(p, "Nyx", ["",""], self.id, ora=self.ora)

    def test_sonno_individuale(self):
        self.testi["Nyx / Vera"] = self.testi.pop("Vera")
        del self.testi["Nyx"]
        self.assertFalse(check(self.testi, "Morning", gear=self.gear, dove=self.zone))
        self.assertTrue(check(self.testi, "Morning", gear=self.gear, dove=self.zone,
                              sonno={"Nyx":"Eccezione fittizia di prova"}))

    def test_ripresa_richiede_gear(self):
        p = self.piano()
        with self.assertRaises(ValueError):
            ricarica(p, "1"*40, None)
        with self.assertRaises(ValueError):
            ricarica(p, "1"*40, None, solo_archivio=True)
        prima, seconda = self.letture(self.id)
        prima["Durin"]["voci"] = seconda["Durin"]["voci"] = ["Apple x3"]
        with self.assertRaisesRegex(ValueError, "Durin"):
            ricarica(p, "1"*40, None, letture=(prima, seconda))

    def test_archivio_in_sola_lettura(self):
        p = self.notte()
        solo = ricarica(p, "1"*40, None, solo_archivio=True)
        with self.assertRaisesRegex(Conflitto, "storico"):
            prossima(solo, "Vera", ["", ""], p["turno"],
                     ora=datetime(2026, 12, 24, 23, tzinfo=DUBLINO))

    def test_dati_incompleti(self):
        del self.orig["Nyx"]
        with self.assertRaises(ValueError):
            self.piano()


if __name__ == "__main__":
    unittest.main()
