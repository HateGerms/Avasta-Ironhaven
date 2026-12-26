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
import efficienza

from check import CASA, ORDINE, TURNI, check, espandi, stampa
from giro import (apri_revisione, avanzamento, ricarica, registra_vuota, DUBLINO, Conflitto, concluso, conferma, crea, leggi, obiettivi,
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

    @staticmethod
    def critica():
        return {
            "squadra": "Vera monta i ripiani mentre Julia riempie le ceste.",
            "dipendenze": "Le ceste sono già in dispensa e si possono usare a terra.",
            "deleghe": "Kacia segue la frutta lasciando Vera libera per i ripiani.",
            "ostacolo": "Manca spazio sugli scaffali, la frutta è già secca.",
            "richiami": "La legna si rivaluta al rientro, il gruppo è in casa.",
            "alternativa": "Mandare Julia ad aiutare Vera lascerebbe ferme le ceste.",
            "esito": "Confermo i due lavori paralleli per avere la frutta pronta.",
        }

    @staticmethod
    def riesame(t, prima, blocchi, mandato, rettifica=False):
        if efficienza.attiva(t, rettifica):
            for b in blocchi:
                b["priorita"] = efficienza.ordina(mandato["fonti"], [
                    dict(id="ceste", risultato="Riempire ceste in dispensa", fonte="P",
                         classe="produzione", impegno="normale"),
                    dict(id="letto", risultato="Recuperare le forze dormendo", fonte="P",
                         classe="vincolo", impegno="breve"),
                    dict(id="chiudi", risultato="Chiudere la porta della dispensa", fonte="P",
                         classe="accessorio", impegno="breve")])
                for n, s in b["strategie"].items():
                    if "riposo" in s["attivita"]:
                        s.update(lavoro="letto", azione="sleep until")
                    else:
                        s.update(lavoro="ceste", azione="build as many" if n == "Vera" else "fill as many",
                                 esclusi={"letto": "Ha appena finito di riposare"})
        bozza = [{k: v for k, v in b.items() if k != "critica"} for b in blocchi]
        r = apri_revisione(t, prima, bozza, mandato)
        beni = "mele pere arance noci pane sale farina uova latte patate cipolle".split()
        for i, gruppo in enumerate(r["confronti"].values()):
            for nome, bene in zip(ORDINE, beni):
                if "obiezioni" in r:
                    dest = obiettivi(t)[i]
                    r["obiezioni"][dest][nome]["contro"] = f"Resta fuori la cesta di {bene}"
                    gruppo[nome]["motivo"] = f"Le {bene} sono già in cucina" if i else f"Le {bene} restano in dispensa"
                    continue
                gruppo[nome] = dict(alternativa=f"Portare le ceste di {bene} alla cucina",
                                    motivo="Manca il ripiano in dispensa" if i == 0 else "La cucina ha ancora frutta")
        return r

    def test_riesame_completo_prima_di_approvare(self):
        t = "2026-12-26_14"
        prepara_scala(self, t)
        b = self.blocco(self.testi)
        r = self.riesame(t, self.orig, [b], self.mandato)
        b["critica"] = self.critica()
        def piano(riesame):
            return crea(t, self.orig, [b], self.zone, *self.letture(t), mandato=self.mandato,
                        riletti=letti(), riesame=riesame)
        with self.assertRaisesRegex(ValueError, "prima di scrivere"):
            apri_revisione(t, self.orig, [b], self.mandato)
        with self.assertRaisesRegex(ValueError, "Riesame separato"):
            piano(None)
        for formula in ("va bene 0", "nessun rilievo squadra"):
            b["critica"]["squadra"] = formula
            with self.assertRaisesRegex(ValueError, "critica"):
                piano(r)
        b["critica"] = self.critica()
        p = piano(r)
        for nome in ORDINE:
            incompleto = deepcopy(r)
            del incompleto["confronti"]["2026-12-26_18"][nome]
            with self.subTest(nome=nome), self.assertRaisesRegex(ValueError, "undici"):
                piano(incompleto)
        gruppo = r["confronti"]["2026-12-26_18"]
        gruppo["Julia"] = gruppo["Iris"]
        with self.assertRaisesRegex(ValueError, "duplicato"):
            piano(r)
        gruppo["Julia"] = dict(alternativa="Va bene anche così", motivo="Buona scelta di lavoro")
        with self.assertRaisesRegex(ValueError, "alternativa"):
            piano(r)
        # Le modifiche in memoria non cambiano la copia salvata.
        self.assertNotEqual(p["riesame"], r)
        b["testi"]["Nyx"] += " Keep the door clear."
        with self.assertRaisesRegex(ValueError, "Bozza cambiata"):
            piano(p["riesame"])

    def test_riesame_rifiuta_riordino_anche_con_note_complete(self):
        t = "2026-12-26_14"
        prepara_scala(self, t)
        self.testi["Aeryth"] = "Sort as many ceramic spacers as you can by size. Lay out the matched sets on the shelf."
        b = self.blocco(self.testi)
        # Simula una bozza arrivata da una copia priva del controllo sul lavoro.
        with patch("giro.verifica_lavori"):
            r = self.riesame(t, self.orig, [b], self.mandato)
            b["critica"] = self.critica()
            p = crea(t, self.orig, [b], self.zone, *self.letture(t), mandato=self.mandato,
                     riletti=letti(), riesame=r)
        with self.assertRaisesRegex(ValueError, "Aeryth: solo riordino"):
            crea(t, self.orig, [b], self.zone, *self.letture(t), mandato=self.mandato,
                 riletti=letti(), riesame=r)
        with self.assertRaisesRegex(ValueError, "Aeryth: solo riordino"):
            ricarica(p, "1"*40, None, letture=self.letture(t))
        with self.assertRaisesRegex(ValueError, "Aeryth: solo riordino"):
            prossima(p, "Vera", self.orig["Vera"], t, ora=self.ora.replace(day=26, hour=14))

    def test_riesame_in_ripresa_e_prima_della_scrittura(self):
        t = "2026-12-26_14"
        prepara_scala(self, t)
        b = self.blocco(self.testi)
        r = self.riesame(t, self.orig, [b], self.mandato)
        b["critica"] = self.critica()
        p = crea(t, self.orig, [b], self.zone, *self.letture(t), mandato=self.mandato,
                 riletti=letti(), riesame=r)
        copia = ricarica(leggi(json.dumps(p)), "1"*40, None, letture=self.letture(t))
        self.assertEqual(p, copia)
        for campo in ("testi", "strategie", "mandato", "prima", "riesame"):
            errato = deepcopy(copia)
            if campo == "testi":
                errato["dopo"]["Nyx"][0] += " Keep the door clear."
            elif campo == "strategie":
                errato["strategie"]["2026-12-26_18"]["Julia"]["scelta"] = "Una nuova strategia"
            elif campo == "mandato":
                errato["mandato"]["fonti"]["P"] = "Lavoro diverso"
            elif campo == "prima":
                errato["prima"]["Nyx"][0] = errato["dopo"]["Nyx"][0]
            else:
                del errato["riesame"]
            with self.subTest(campo=campo), self.assertRaisesRegex(ValueError, "riesame|Riesame"):
                ricarica(errato, "1"*40, None, letture=self.letture(t))
            with self.subTest(campo=campo), self.assertRaisesRegex(ValueError, "riesame|Riesame"):
                prossima(errato, "Vera", self.orig["Vera"], t, ora=self.ora.replace(day=26, hour=14))

    def test_critica_dal_giro_del_noon_non_dalla_destinazione(self):
        self.id = "2026-12-26_06"
        prepara_scala(self, self.id)
        vecchio = self.piano()
        self.assertNotIn("critica", vecchio)
        self.assertEqual(ricarica(vecchio, "1"*40, None, letture=self.letture(self.id)), vecchio)
        self.id = "2026-12-26_10"
        prepara_scala(self, self.id)
        with self.assertRaisesRegex(ValueError, "2026-12-26_14.*critica"):
            self.piano()

    def test_critica_blocca_note_mancanti_generiche_o_duplicate(self):
        t = "2026-12-26_14"
        prepara_scala(self, t)
        note = self.critica()
        blocco = dict(self.blocco(self.testi), critica=note)
        for campo in list(note):
            with self.subTest(campo=campo), self.assertRaisesRegex(ValueError, "critica"):
                blocco["critica"] = {k: v for k, v in note.items() if k != campo}
                crea(t, self.orig, [blocco], self.zone, *self.letture(t), mandato=self.mandato, riletti=letti())
        for valore in (None, True, "", "OK.", "N/A", "Tutto ok", "da fare", note["alternativa"].upper()):
            with self.subTest(valore=valore), self.assertRaisesRegex(ValueError, "critica"):
                blocco["critica"] = dict(note, esito=valore)
                crea(t, self.orig, [blocco], self.zone, *self.letture(t), mandato=self.mandato, riletti=letti())

    def test_critica_privata_ripresa_e_rettifica(self):
        t = "2026-12-26_10"
        prepara_scala(self, t)
        blocco = dict(self.blocco(self.testi), critica=self.critica())
        p = crea(t, self.orig, [blocco], self.zone, *self.letture(t), mandato=self.mandato, riletti=letti())
        dest = "2026-12-26_14"
        blocco["critica"].clear()
        self.assertEqual(p["critica"], {dest: self.critica()})
        copia = ricarica(leggi(json.dumps(p)), "1"*40, None, letture=self.letture(t))
        ora = self.ora.replace(day=26, hour=10)
        self.assertEqual(prossima(copia, "Vera", self.orig["Vera"], t, ora=ora), (1, self.testi["Vera"]))
        with self.assertRaisesRegex(ValueError, "critica"):
            self.correggi(p)  # La rettifica deve contenere una propria revisione.
        critica = dict(self.critica(), esito="Solo Durin cambia frutta come richiesto, ceste già pronte.")
        rettifica = self.correggi(p, critica=critica)
        riletta = self.rileggi(rettifica, [self.coppia(p)])
        self.assertNotIn("riesame", p)
        self.assertEqual(set(riletta["riesame"]["confronti"][dest]), set(ORDINE))
        self.assertEqual(riletta["critica"][dest], critica)
        self.assertEqual(p["critica"][dest], self.critica())
        del copia["critica"]
        with self.assertRaisesRegex(ValueError, "critica"):
            ricarica(copia, "1"*40, None, letture=self.letture(t))
        with self.assertRaisesRegex(ValueError, "critica"):
            prossima(copia, "Vera", self.orig["Vera"], t, ora=ora)

    def test_critica_notte_distinta_anche_per_la_riserva(self):
        t = "2026-12-26_22"
        prepara_scala(self, t)
        pre = self.blocco({n: self.testi[n] if n == "Nyx" else "Fold your blanket. Then sleep until dawn."
                           for n in ORDINE})
        morn = self.blocco(dict(self.testi, Nyx="Fold your blanket. Then sleep until noon."))
        pre["critica"] = dict(self.critica(), squadra="Nyx lavora mentre gli altri dormono.",
                              deleghe="Gli abitanti dormono fino al mattino.",
                              alternativa="La squadra riposerebbe meno anticipando le consegne.",
                              esito="Solo Nyx riempie le ceste già disponibili.")
        m = assegna(raccogli([], []), dict(self.mandato["decisioni"], P=["Iris", 2, "fruit"]))
        r = self.riesame(t, self.orig, [pre, morn], m)
        def piano_notte():
            return crea(t, self.orig, [pre, morn], self.zone, *self.letture(t), mandato=m,
                        riletti=letti(), riesame=r)
        with self.assertRaisesRegex(ValueError, "2026-12-27_06.*critica"):
            piano_notte()
        morn["critica"] = deepcopy(pre["critica"])
        with self.assertRaisesRegex(ValueError, "separatamente"):
            piano_notte()
        morn["critica"] = self.critica()
        self.assertEqual(piano_notte()["critica"], dict(zip(obiettivi(t), [pre["critica"], morn["critica"]])))
        prima, seconda = obiettivi(t)
        r["confronti"][seconda] = deepcopy(r["confronti"][prima])
        with self.assertRaisesRegex(ValueError, "seconda destinazione"):
            piano_notte()
        del r["confronti"][seconda]
        with self.assertRaisesRegex(ValueError, "ogni destinazione"):
            piano_notte()

    def test_gundren_alleato_nominabile_senza_delega_o_casella(self):
        self.assertTrue(self.controlla())
        self.testi["Nymeris"] = "Teach Gundren Ironskin to read the map until he traces the exit. Fold the map. Give it to Gundren."
        self.assertTrue(self.controlla())
        self.assertIn("Gundren Ironskin, alleato autonomo", self.log.getvalue())
        self.testi["Gundren"] = self.testi["Nymeris"]
        self.assertFalse(self.controlla())
        self.assertIn("nome sconosciuto", self.log.getvalue())

    def test_gundren_assente_blocca_anche_il_cognome(self):
        for nome in ("Gundren", "Ironskin", "Gundren Ironskin", "ironskin"):
            with self.subTest(nome=nome):
                self.testi["Nymeris"] = f"Teach {nome} to read the map until he traces the exit. Fold the map. Put it in your pack."
                self.assertTrue(self.controlla())
                blocco = dict(self.blocco(self.testi), assenti=["Reptile", "Gundren"])
                with self.assertRaisesRegex(ValueError, "Controllo fallito"):
                    crea(self.id, self.orig, [blocco], self.zone, *self.letture(self.id),
                         mandato=self.mandato, riletti=letti())
                self.assertIn("Gundren e' fuori zona", self.log.getvalue())

    def test_gundren_assente_senza_incarichi(self):
        self.assertTrue(check(self.testi, "Noon", dove=self.zone, gear=self.gear, assenti=["Gundren", "Reptile"]))
        self.assertFalse(check(self.testi, "Noon", dove=self.zone, gear=self.gear, dormono=["Gundren"]))

    def test_gundren_protezione_oggetti_alieni(self):
        for nome in ("Gundren Ironskin", "Ironskin"):
            with self.subTest(nome=nome):
                self.testi["Nymeris"] = f"Sort as many baskets as you can. Give {nome} the alien artifacts."
                self.assertFalse(self.controlla())
                self.assertIn("oggetto alieno", self.log.getvalue())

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

    def test_ordine_cancellato_dopo_la_conferma(self):
        # Davide svuota a mano una casella già confermata e il giro si interrompe.
        originale = self.piano()
        p = conferma(originale, "Vera", originale["dopo"]["Vera"], self.id, ora=self.ora)
        stato = leggi(json.dumps(avanzamento(p, "1"*40)))
        ripreso = ricarica(originale, "1"*40, stato, letture=self.letture(self.id))
        with self.assertRaises(Conflitto):
            prossima(ripreso, "Vera", ["", ""], self.id, ora=self.ora)
        # Senza la conferma salvata per persona la ripresa la riproporrebbe: per questo resta per persona.
        senza = ricarica(originale, "1"*40, None, letture=self.letture(self.id))
        self.assertEqual(prossima(senza, "Vera", ["", ""], self.id, ora=self.ora), (1, originale["dopo"]["Vera"][0]))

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


    @staticmethod
    def file_github(valore):
        from scala import _sha
        testo = json.dumps(valore, ensure_ascii=False, indent=2) + "\n"
        return dict(content=testo, sha=_sha(testo))

    def coppia(self, p, nomi=None):
        file = self.file_github(p)
        conferme = avanzamento(p, file["sha"])
        conferme["verificati"] = list(ORDINE if nomi is None else nomi)
        return file, self.file_github(conferme)

    def correggi(self, base, *, catena=None, prima=None, cambi=None, limiti=None, voce="R01", critica=None):
        catena = [self.coppia(base)] if catena is None else catena
        piano, conferme = catena[-1]
        prima = deepcopy(base["dopo"]) if prima is None else prima
        cambi = {"Durin": [1]} if cambi is None else cambi
        blocchi = []
        for i, dest in enumerate(base["destinazioni"], 1):
            testi = {n: v[i-1] for n, v in prima.items()}
            for n, numeri in cambi.items():
                if i in numeri:
                    testi[n] = (testi[n].replace("dried apples", "dried pears")
                                .replace("dried fruit", "dried apples").replace("blanket", "quilt"))
            blocchi.append(self.blocco(testi))
            if critica is not None:
                blocchi[-1]["critica"] = critica
        r = dict(piano=piano["sha"], verifiche=conferme["sha"], richiesta=voce, direttiva="a"*40,
                 caselle=cambi if limiti is None else limiti)
        fonti = raccogli(["Modifica la consegna di prova"], [])
        m = assegna(fonti, dict(base["mandato"]["decisioni"], R01=["vincolo", "Solo i cambi indicati"]))
        t = base["turno"]
        rsm = self.riesame(t, prima, blocchi, m, rettifica=True) if critica else None
        return crea(t, prima, blocchi, self.zone, *self.letture(t), mandato=m,
                    riletti=letti(), rettifica=r, precedenti=catena, riesame=rsm)

    def rileggi(self, p, catena, stato=None, archivio=False):
        file = self.file_github(p)
        return ricarica(p, file["sha"], stato, precedenti=catena, riletto=file,
                        letture=None if archivio else self.letture(p["turno"]), solo_archivio=archivio)

    def test_nuova_rettifica_evening_conserva_il_piano_originario(self):
        t = "2026-12-26_14"
        prepara_scala(self, t)
        b = self.blocco(self.testi)
        r = self.riesame(t, self.orig, [b], self.mandato)
        b["critica"] = self.critica()
        iniziale = crea(t, self.orig, [b], self.zone, *self.letture(t), mandato=self.mandato,
                        riletti=letti(), riesame=r)
        catena = [self.coppia(iniziale)]
        nuovo = self.correggi(iniziale, catena=catena, critica=self.critica())
        riletto = self.rileggi(nuovo, catena)
        self.assertNotIn("priorita", iniziale)
        self.assertIn("priorita", riletto)
        self.assertIn("obiezioni", riletto["riesame"])
        self.assertEqual([n for n in ORDINE if riletto["dopo"][n] != iniziale["dopo"][n]], ["Durin"])

    def test_rettifica_immutabile_e_ripresa(self):
        iniziale = self.piano()
        catena = [self.coppia(iniziale)]
        nuovo = self.correggi(iniziale, cambi={"Durin": [1], "Nyx": [1]})
        sito = deepcopy(iniziale["dopo"])
        with self.assertRaises(Conflitto):
            prossima(nuovo, "Nyx", sito["Nyx"], self.id, ora=self.ora)
        p = self.rileggi(nuovo, catena)
        for n in ORDINE:
            azione = prossima(p, n, sito[n], self.id, ora=self.ora)
            if n in ("Nyx", "Durin"):
                self.assertEqual(azione, (1, nuovo["dopo"][n][0]))
                sito[n][0] = azione[1]
            else:
                self.assertIsNone(azione)
            if n == "Nyx":
                # Interruzione dopo Save e prima della conferma.
                p = self.rileggi(nuovo, catena, avanzamento(p, p.sha))
                self.assertIsNone(prossima(p, n, sito[n], self.id, ora=self.ora))
            p = conferma(p, n, sito[n], self.id, ora=self.ora)
        self.assertTrue(concluso(p, sito, self.id, ora=self.ora))
        self.assertEqual(self.coppia(iniziale), catena[0])
        self.assertEqual(nuovo["verificati"], [])
        with self.assertRaises(Conflitto):
            prossima(p, "Nyx", iniziale["dopo"]["Nyx"], self.id, ora=self.ora)

    def test_rettifica_non_acquisisce_ordini_manuali(self):
        p = self.piano()
        for valore in ("ripe", "new"):
            sito = deepcopy(p["dopo"])
            sito["Durin"][0] = self.testi["Durin"].replace("baskets", valore + " baskets")
            with self.assertRaises(Conflitto):
                self.correggi(p, prima=sito)
        self.orig["Durin"][0] = self.testi["Durin"]
        with self.assertRaises(Conflitto):
            self.correggi(self.piano())

    def test_rettifica_solo_caselle_indicate_e_confermate(self):
        b = self.piano()
        for limiti in ({}, {"Nyx": [1]}, {"Durin": [2]}, {"Durin": [True]}, {"Durin": [1, 1]}):
            with self.subTest(limiti=limiti), self.assertRaises(Conflitto):
                self.correggi(b, limiti=limiti)
        with self.assertRaises(Conflitto):
            self.correggi(b, catena=[self.coppia(b, ["Nyx"])])
        with self.assertRaises(Conflitto):
            self.correggi(b, voce="R02")
        with self.assertRaises(Conflitto):
            self.correggi(b, voce="P")

    def test_rettifica_verifica_file_e_stato(self):
        b = self.piano()
        p = self.correggi(b)
        for i in [0, 1]:
            coppia = self.coppia(b)
            coppia[i]["content"] += " "
            with self.assertRaises(Conflitto):
                self.rileggi(p, [coppia])
        with self.assertRaises(Conflitto):
            self.rileggi(p, [self.coppia(b, ["Durin"])])
        with self.assertRaises(Conflitto):
            self.rileggi(p, [self.coppia(b)], avanzamento(b, "1"*40))
        with self.assertRaises(Conflitto):
            ricarica(p, self.file_github(p)["sha"], None, letture=self.letture(self.id))
        with self.assertRaises(Conflitto):
            self.rileggi(p, [])
        r = self.rileggi(p, [self.coppia(b)])
        r["dopo"]["Durin"][0] = "Sort all fresh pears."
        with self.assertRaises(Conflitto):
            prossima(r, "Durin", b["dopo"]["Durin"], self.id, ora=self.ora)

    def test_rettifica_finestra_e_intervento_successivo(self):
        b = self.piano()
        p = self.rileggi(self.correggi(b), [self.coppia(b)])
        for caselle in (["Manual edit.", ""], ["", ""], [self.testi["Durin"], "Manual edit."]):
            with self.assertRaises(Conflitto):
                prossima(p, "Durin", caselle, self.id, ora=self.ora)
        with self.assertRaises(Conflitto):
            prossima(p, "Durin", b["dopo"]["Durin"], self.id, ora=self.ora.replace(hour=10))

    def test_rettifiche_consecutive(self):
        b = self.piano()
        uno = self.correggi(b)
        catena = [self.coppia(b), self.coppia(uno)]
        due = self.correggi(uno, catena=catena, cambi={"Nyx": [1], "Durin": [1]})
        self.assertIn("pears", due["dopo"]["Durin"][0])
        self.assertEqual(due["prima"], uno["dopo"])
        self.assertEqual(self.rileggi(due, catena), due)
        for incompleta in (catena[1:], catena[:1], catena[::-1]):
            with self.assertRaises(Conflitto):
                self.rileggi(due, incompleta)

    def test_rettifica_midnight_e_riesame_dopo_imprevisto(self):
        b = self.notte()
        p = self.correggi(b, cambi={"Durin": [2]})
        r = self.rileggi(p, [self.coppia(b)])
        self.assertEqual(prossima(r, "Durin", b["dopo"]["Durin"], b["turno"],
                                  ora=self.ora.replace(hour=23)), (2, p["dopo"]["Durin"][1]))
        notte = self.rileggi(p, [self.coppia(b)], leggi(self.coppia(p)[1]["content"]), archivio=True)
        giorno = p["destinazioni"][0]
        prepara_scala(self, giorno)
        prima = {n: [v[1], None] for n, v in p["dopo"].items()}
        testi = {n: v[0] for n, v in prima.items()}
        testi["Durin"] = testi["Durin"].replace("apples", "pears")
        riesame = crea(giorno, prima, [self.blocco(testi)], self.zone, *self.letture(giorno),
                       mandato=self.mandato, riserva=notte, riletti=letti())
        self.assertEqual(riesame["dopo"]["Durin"], [testi["Durin"], None])
        self.assertEqual(riesame["dopo"]["Nyx"], prima["Nyx"])

    def test_rettifica_non_acquisisce_seconda_nascosta(self):
        self.orig["Durin"][1] = None
        with self.assertRaises(Conflitto):
            self.correggi(self.notte(), cambi={"Durin": [2]})

    def test_solo_una_casella_corretta_alla_volta_dopo_midnight(self):
        notte = self.notte()
        p = self.correggi(notte, cambi={"Durin": [1, 2]})
        r = self.rileggi(p, [self.coppia(notte)])
        pre, mattino = p["dopo"]["Durin"]
        iniziali = notte["dopo"]["Durin"]
        def azione(attuali):
            return prossima(r, "Durin", attuali, p["turno"], ora=self.ora.replace(hour=23))
        self.assertEqual(azione(iniziali), (1, pre))
        self.assertEqual(azione([pre, iniziali[1]]), (2, mattino))
        self.assertIsNone(azione([pre, mattino]))
        with self.assertRaises(Conflitto):
            azione([pre, "New human edit."])

    def test_manualita_conservata_attraverso_le_rettifiche(self):
        base = self.piano()
        manuale = deepcopy(base["dopo"])
        manuale["Nyx"][0] = manuale["Nyx"][0].replace("baskets", "small baskets")
        uno = self.correggi(base, prima=manuale)
        self.assertEqual(uno["dopo"]["Nyx"], manuale["Nyx"])
        with self.assertRaises(Conflitto):
            self.correggi(uno, catena=[self.coppia(base), self.coppia(uno)], cambi={"Nyx": [1]})

    def test_riserva_osservata_vuota_dopo_la_prima(self):
        self.orig["Durin"] = ["", None]
        p = self.notte()
        t = p["turno"]
        ora = self.ora.replace(hour=23)
        pre, mattino = p["dopo"]["Durin"]
        file = self.file_github(p)
        for dati in (["", None], [pre, None], [pre, mattino], [pre, "Manual"], ["Manual", ""]):
            with self.assertRaises(Conflitto):
                registra_vuota(p, "Durin", dati, t, ora=ora)
        viste = registra_vuota(p, "Durin", [pre, ""], t, ora=ora)
        parziale = avanzamento(viste, file["sha"])
        self.assertNotIn("seconde_vuote", avanzamento(p, file["sha"]))
        self.assertEqual(parziale["verificati"], [])
        self.assertEqual(parziale["seconde_vuote"], {"Durin": [pre, ""]})
        with self.assertRaises(Conflitto):
            self.correggi(p, catena=[(file, self.file_github(parziale))], cambi={"Durin": [2]})
        r = ricarica(p, file["sha"], parziale, letture=self.letture(t))
        with self.assertRaises(Conflitto):
            prossima(r, "Durin", [pre, "Manual"], t, ora=ora)
        confermato = conferma(r, "Durin", [pre, mattino], t, ora=ora)
        stato = avanzamento(confermato, file["sha"])
        coppia = (file, self.file_github(stato))
        variante = self.correggi(p, catena=[coppia], cambi={"Durin": [2]})
        self.assertEqual(self.rileggi(variante, [coppia])["prima"]["Durin"], [pre, mattino])
        archivio = ricarica(p, file["sha"], stato, solo_archivio=True)
        giorno = p["destinazioni"][0]
        prepara_scala(self, giorno)
        prima = {n: [v[1], None] for n, v in p["dopo"].items()}
        testi = {n: v[0] for n, v in prima.items()}
        testi["Durin"] = testi["Durin"].replace("fruit", "pears")
        def riesame():
            return crea(giorno, prima, [self.blocco(testi)], self.zone, *self.letture(giorno),
                        mandato=self.mandato, riserva=archivio, riletti=letti())
        self.assertEqual(riesame()["dopo"]["Durin"], [testi["Durin"], None])
        prima["Durin"][0] = "Different human instruction."
        with self.assertRaises(Conflitto):
            riesame()

    def test_prova_vuota_errata_o_di_giorno(self):
        for genera in (self.piano, self.notte):
            p = genera()
            stato = avanzamento(p, "1"*40)
            stato["seconde_vuote"] = {"Durin": ["Other text", ""]}
            with self.assertRaises(Conflitto):
                ricarica(p, "1"*40, stato, letture=self.letture(p["turno"]))

    def test_correzione_dopo_pre_dawn_con_riserva_invariata(self):
        notte = self.notte()
        t = notte["destinazioni"][0]
        prepara_scala(self, t)
        prima = {n: [v[1], None] for n, v in notte["dopo"].items()}
        testi = {n: v[0] for n, v in prima.items()}
        p = crea(t, prima, [self.blocco(testi)], self.zone, *self.letture(t),
                 mandato=self.mandato, riletti=letti())
        with self.assertRaises(Conflitto):
            self.correggi(p)
        catena = [self.coppia(notte), self.coppia(p)]
        nuovo = self.correggi(p, catena=catena)
        r = self.rileggi(nuovo, catena)
        self.assertEqual(prossima(r, "Durin", prima["Durin"], t, ora=self.ora.replace(day=25, hour=3)),
                         (1, nuovo["dopo"]["Durin"][0]))


if __name__ == "__main__":
    unittest.main()
