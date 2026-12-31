"""Simulazioni isolate per il giro di manutenzione. Nessuna chiamata di rete."""
import csv
from datetime import date
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import manutenzione
from manutenzione import (AVVIO, DATI, PRIMO, aggiorna, andamento, calendario, dopo, proposta, restanti, ricostruisci,
                          unici)


class Manutenzione(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.registri = self.root / "registri"
        self.registri.mkdir()
        a = self.root / "allineamenti"
        a.mkdir()
        (self.root / "attese.md").write_text("Prima\n| **Aron · manutenzione in prova**. <!--aron--><!--/aron--> | Qui | Oggi |\nDopo\n")
        self.diario = a / "aron.jsonl"
        self.pagina = a / "manutenzione.md"
        self.catalogo = []
        for i in range(59, 95):
            k = {59: "tornio", 60: "fresa", 61: "argano", 62: "riservato"}.get(i, f"bene_{i}")
            self.catalogo.append(dict(zip(DATI, (k, "Lavorazioni" if i <= 60 else "Officina", k, str(i),
                                      "?", "Riservato" if i == 62 else "Aron",
                                      "1" if i == 61 else "0", "Stato iniziale", "Lavorazioni" if i <= 60 else "Officina"))))
        f = io.StringIO()
        out = csv.DictWriter(f, fieldnames=DATI)
        out.writeheader()
        out.writerows(self.catalogo)
        (a / "beni.csv").write_text(f.getvalue(), encoding="utf-8")
        self.eventi = []
        t = PRIMO
        while t <= "2026-12-24_02":
            self.eventi.append({"turno": t})
            t = dopo(t)
        self.diario.write_text("".join(json.dumps(e) + "\n" for e in self.eventi), encoding="utf-8")
        aggiorna(self.root)

    def evento(self, ora, **voci):
        t = "2026-12-24_" + ora
        e = dict(turno=t, **voci)
        self.eventi.append(e)
        return e

    def giro(self, ora, **voci):
        e = self.evento(ora, **voci)
        righe = [e["turno"]]
        for k, s in e.get("ispezioni", {}).items():
            righe.append(f"Aron [{k}] {s}")
        for k, s in e.get("assenze", {}).items():
            righe.append(f"Assenza Aron [{k}] {s}")
        for k, s in e.get("chiarite", {}).items():
            righe.append(f"Chiusura assenza [{k}] {s}")
        if "rapporto" in e:
            righe.append(f"Rapporto Aron [{e['rapporto']}] {e['nota']}")
        (self.registri / (e["turno"] + ".md")).write_text("\n".join(righe), encoding="utf-8")
        return aggiorna(self.root, e)

    def stato(self):
        return ricostruisci(self.catalogo, self.eventi)

    def test_primo_settore_e_copertura(self):
        a = calendario(self.stato(), self.eventi)
        self.assertEqual({k for k in a if a[k] == AVVIO}, {"tornio", "fresa"})
        self.assertNotIn("riservato", a)
        self.assertEqual(len(a), 35)
        self.assertEqual(a["argano"], date(2026, 12, 25))

    def test_nominata_dal_narratore_vale_come_controllata(self):
        self.assertIn("**0 su 36 confermate.**", self.pagina.read_text(encoding="utf-8"))
        vista = self.giro("06", citati=["tornio"])
        self.assertIn("## Confermate dal narratore", vista)
        self.assertIn("**1 su 36 confermate.**", vista)
        self.assertIn("- **Lavorazioni** · 1 su 2 · da far nominare: fresa", vista)
        self.assertFalse(self.stato()["tornio"]["controllo"])

    def test_scadenza_cinque_giorni_dopo_l_ultima_menzione(self):
        self.giro("06", citati=["tornio"])
        vista = aggiorna(self.root, controlla=True)
        self.assertIn("- **Poi** · tornio · 29/12", vista)
        self.assertIn("| [24/12/26 · 06](../registri/2026-12-24_06.md) | — | 29/12/26 | Aron |", vista)
        self.assertIn("Giorno di riferimento 24/12/26.", vista)
        self.assertIn("fresa · ultima menzione ignota", vista)

    def scrivi_nomi_e_lettura(self, turno, scene):
        (self.root / "allineamenti" / "nomi.csv").write_text(
            "id,gruppo,modello\n" + "".join(f"{b['id']},Workshop,{b['id']}\n" for b in self.catalogo if b['id'] not in ("tornio", "fresa"))
            + "tornio,Workshop,\\blathe\\b(?![- ]bed)(?! tool)\nfresa,Workshop,milling machine\n", encoding="utf-8")
        d = self.root / "letture"
        d.mkdir(exist_ok=True)
        (d / (turno + ".json")).write_text(json.dumps({"Iris": {"scene": scene, "intestazione": "use the milling machine"}}),
                                           encoding="utf-8")

    def test_ricerca_dei_nomi_nelle_cronache(self):
        from manutenzione import modelli, nominate
        self.scrivi_nomi_e_lettura("2026-12-24_06", ["You turned the shaft on the heavy lathe's chuck. "
                                                     "The lathe bed boring machine stood idle beside the lathe tool blanks."])
        trovate = nominate(self.root, "2026-12-24_06", modelli(self.root))
        self.assertEqual(set(trovate), {"tornio"})
        self.assertEqual(len(trovate["tornio"]), 1)
        self.assertIsNone(nominate(self.root, "2026-12-24_10", modelli(self.root)))

    def test_macchina_nominata_va_citata_o_scartata(self):
        self.scrivi_nomi_e_lettura("2026-12-24_06", ["There is no milling machine here yet. You used the lathe."])
        with self.assertRaisesRegex(ValueError, "assenti da citati o scartati: fresa"):
            self.giro("06", citati=["tornio"])
        self.eventi.pop()
        self.giro("06", citati=["tornio"], scartati={"fresa": "Il narratore dice che non c'è"})
        self.assertEqual(self.stato()["fresa"]["menzione"], "?")

    def test_nomi_csv_copre_tutte_le_macchine(self):
        self.scrivi_nomi_e_lettura("2026-12-24_06", [])
        p = self.root / "allineamenti" / "nomi.csv"
        p.write_text("\n".join(r for r in p.read_text(encoding="utf-8").splitlines() if not r.startswith("fresa,")) + "\n",
                     encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "nomi.csv col catalogo: fresa"):
            aggiorna(self.root)

    def test_menzione_delega_e_ispezione_sono_distinte(self):
        self.giro("06", citati=["tornio"])
        self.giro("10", incarichi=["tornio", "fresa"])
        self.assertEqual(self.stato()["tornio"]["menzione"], "2026-12-24_06")
        self.assertFalse(self.stato()["tornio"]["controllo"])
        self.giro("14", citati=["tornio"], ispezioni={"tornio": "Il tornio è stabile"})
        self.giro("18", citati=["tornio"])
        s = self.stato()
        self.assertEqual(s["tornio"]["menzione"], "2026-12-24_18")
        self.assertEqual(s["tornio"]["controllo"], "2026-12-24_14")
        self.assertFalse(s["fresa"]["controllo"])
        self.assertTrue(s["fresa"]["incarico"])
        self.assertGreater(calendario(s, self.eventi)["tornio"], AVVIO)
        self.giro("22", rapporto="parziale", nota="Fresatrice ancora da verificare")
        self.assertEqual(calendario(self.stato(), self.eventi)["fresa"], date(2026, 12, 25))
        self.assertEqual(aggiorna(self.root, controlla=True), self.pagina.read_text(encoding="utf-8"))

    def test_mancata_risposta(self):
        self.giro("06")
        self.giro("10", incarichi=["tornio"])
        self.giro("14")
        self.giro("18")
        with self.assertRaises(ValueError):
            self.giro("22")
        self.eventi.pop()
        self.giro("22", rapporto="assente", nota="Nessuna risposta nel resoconto")
        self.assertTrue(self.stato()["tornio"]["incarico"])
        self.assertEqual(self.stato()["tornio"]["condizione"], "Stato iniziale")

    def test_guasto_urgente_e_chiusura_esplicita(self):
        self.giro("06", citati=["bene_90"], guasti={"bene_90": "Un supporto allentato"})
        self.assertEqual(calendario(self.stato(), self.eventi)["bene_90"], AVVIO)
        self.giro("10", citati=["bene_90"])
        self.assertTrue(self.stato()["bene_90"]["problema"])
        self.giro("14", citati=["bene_90"], risolti=["bene_90"], stati={"bene_90": "Supporto saldo e provato"})
        self.assertFalse(self.stato()["bene_90"]["problema"])

    def test_ripresa_e_conflitto(self):
        self.giro("06", citati=["argano"])
        prima = self.diario.read_bytes(), self.pagina.read_bytes()
        aggiorna(self.root, self.eventi[-1])
        with self.assertRaises(ValueError):
            aggiorna(self.root, {"turno": "2026-12-24_06"})
        with self.assertRaises(ValueError):
            aggiorna(self.root, {"turno": "2026-12-24_14"})
        self.assertEqual(prima, (self.diario.read_bytes(), self.pagina.read_bytes()))

    def test_ispezione_senza_riscontro(self):
        self.giro("06")
        self.giro("10", incarichi=["tornio"])
        e = self.evento("14", citati=["tornio"], ispezioni={"tornio": "Il tornio è stabile"})
        (self.registri / (e["turno"]+".md")).write_text(e["turno"] + "\nAron deve controllare il tornio.")
        with self.assertRaisesRegex(ValueError, "riscontro"):
            aggiorna(self.root, e)

    def test_ignoto_riservato_e_duplicato(self):
        for v in ({"citati": ["fantasma"]}, {"incarichi": ["riservato"]}, {"citati": ["argano", "argano"]},
                  {"ispezioni": {"argano": "La fune regge"}}, {"rapporto": "ricevuto"}):
            with self.subTest(v=v), self.assertRaises(ValueError):
                ricostruisci(self.catalogo, self.eventi + [{"turno": "2026-12-24_06"}, dict(turno="2026-12-24_10", **v)])
        with self.assertRaises(ValueError):
            json.loads('{"turno":1,"turno":2}', object_pairs_hook=unici)

    def test_bene_nuovo_e_spostamento(self):
        nuovo = dict(bene="Compressore", settore="Officina", postazione="Officina", accesso="Aron", critico="0", condizione="Pronto")
        self.giro("06", nuovi={"compressore": nuovo}, citati=["compressore"])
        self.giro("10", citati=["compressore"], spostati={"compressore": "Lavorazioni"},
                  postazioni={"compressore": "Lavorazioni"}, nota="Macchina trasferita")
        self.assertEqual(self.stato()["compressore"]["settore"], "Lavorazioni")
        self.assertIn("compressore", calendario(self.stato(), self.eventi))
        self.giro("14", accessi={"compressore": "Missione"}, nota="Partito con la squadra")
        self.assertNotIn("compressore", calendario(self.stato(), self.eventi))

    def test_stato_e_vista_non_allineati(self):
        (self.registri / "2026-12-24_06.md").write_text("2026-12-24_06")  # il registro c'è, l'evento del diario no
        with self.assertRaisesRegex(ValueError, "Diario e registri non allineati"):
            aggiorna(self.root, controlla=True)
        self.giro("06")
        aggiorna(self.root, controlla=True)
        self.pagina.write_text("Modifica esterna")
        with self.assertRaisesRegex(ValueError, "Ricalcolare"):
            aggiorna(self.root, controlla=True)

    def test_richiamo_unico_e_localizzato(self):
        p = self.root / "attese.md"
        self.assertIn("Confermate dal narratore 0 su 36. Service da fare · Resto della casa, tutta la zona, 35 macchine. "
                      "Scadute o in scadenza domani · argano, bene_63, bene_64, bene_65 e altre 31.", p.read_text())
        self.giro("06")
        self.giro("10", citati=["tornio"], ispezioni={"tornio": "Il tornio è stabile"})
        self.assertIn("Ultima verifica 24/12/26 · 10 in Lavorazioni.", p.read_text())
        self.assertTrue(p.read_text().startswith("Prima\n"))
        self.assertTrue(p.read_text().endswith("\nDopo\n"))
        p.write_text(p.read_text() * 2)
        prima = self.diario.read_bytes()
        with self.assertRaisesRegex(ValueError, "richiamo"):
            self.giro("14")
        self.assertEqual(self.diario.read_bytes(), prima)

    def test_due_giornate_senza_risposta_non_bloccano_la_rotazione(self):
        for d in ("24", "25"):
            for h in ("06", "10", "14", "18", "22"):
                e = {"turno": f"2026-12-{d}_{h}"}
                if h == "10":
                    e["incarichi"] = ["tornio", "fresa"]
                if h == "22":
                    e.update(rapporto="assente", nota="Da verificare sul posto")
                self.eventi.append(e)
            if d == "24":
                self.eventi.append({"turno": "2026-12-25_02"})
        b = self.stato()
        self.assertEqual(b["tornio"]["tentativi"], 2)
        self.assertFalse(b["tornio"]["controllo"])
        self.assertEqual(calendario(b, self.eventi)["argano"], date(2026, 12, 26))

    def test_seguito_dello_stesso_giorno_non_riapre_la_delega(self):
        # Caso reale del 25 dicembre: ispezione dei due forni al Noon, pulizia indicata da Aron all'Afternoon.
        coppia = ["tornio", "fresa"]
        self.giro("06")
        self.giro("10", incarichi=coppia, citati=coppia, ispezioni={k: "Da pulire e oliare" for k in coppia})
        self.giro("14", incarichi=coppia, citati=coppia, stati={k: "Pulito e oliato a freddo" for k in coppia})
        b = self.stato()
        for k in coppia:
            self.assertEqual((b[k]["tentativi"], b[k]["incarico"]), (0, ""))
            self.assertEqual(b[k]["condizione"], "Pulito e oliato a freddo")
        self.assertNotIn("Incarichi senza esito", self.pagina.read_text(encoding="utf-8"))
        a = calendario(b, self.eventi)
        self.assertEqual(a["argano"], date(2026, 12, 25))
        self.assertGreater(min(a[k] for k in coppia), date(2026, 12, 25))
        self.assertEqual(andamento(self.eventi)[0], 2)

    def test_carico_da_due_a_tre_riapertura(self):
        richiesti = ["tornio", "fresa"]
        self.giro("06")
        self.giro("10", incarichi=richiesti)
        self.giro("14", citati=richiesti, ispezioni={k: "Macchina in ordine" for k in richiesti})
        self.giro("18")
        self.assertEqual(andamento(self.eventi)[0], 2)
        self.giro("22", rapporto="ricevuto", nota="Verificate entrambe le macchine")
        a = calendario(self.stato(), self.eventi)
        self.assertEqual(len([k for k in a if a[k] == date(2026, 12, 25)]), 3)
        vista = aggiorna(self.root, controlla=True)
        self.assertIn("Riscontri **2/2**.", vista)
        self.assertNotIn("Limite", vista)
        self.assertEqual(aggiorna(self.root, self.eventi[-1]), vista)

    def test_carico_con_parziali_e_controlli_spontanei(self):
        eventi = []
        for i, (n, v, esito, limite) in enumerate((
            (2, 2, "ricevuto", 3), (3, 3, "ricevuto", 4), (4, 2, "parziale", 2),
            (2, 0, "assente", 2), (2, 0, "rinviato", 2), (2, 1, "ricevuto", 1),
            (1, 0, "parziale", 1), (1, 1, "ricevuto", 2), (1, 1, "ricevuto", 2)
        )):
            d = "2027-01-" + str(i+10)
            ids = [f"m{j}" for j in range(n)]
            ispezioni = dict.fromkeys(ids[:v] + ["extra"], "Macchina in ordine")
            eventi.extend([dict(turno=d+"_10", incarichi=ids),
                           dict(turno=d+"_14", incarichi=ids, citati=ids),
                           dict(turno=d+"_18", ispezioni=ispezioni),
                           dict(turno=d+"_22", rapporto=esito, ispezioni=ispezioni)])
            carico, esiti = andamento(eventi)
            self.assertEqual(carico, limite)
            self.assertEqual(esiti[-1]["extra"], ["extra"])
            self.assertEqual(len(esiti[-1]["confermati"]), v)
            self.assertEqual(len(esiti[-1]["richiesti"]), n)

    def test_solo_macchine_e_una_zona(self):
        self.catalogo[-1]["postazione"] = "-"
        self.catalogo[-2]["postazione"] = "Altra postazione"
        b = self.stato()
        proposte = calendario(b, self.eventi)
        self.assertNotIn("bene_94", proposte)
        for d in set(proposte.values()):
            self.assertEqual(len({b[k]["settore"] for k, g in proposte.items() if g == d}), 1)
        self.evento("06", citati=["bene_94"])
        self.evento("10", incarichi=["bene_94"])
        with self.assertRaisesRegex(ValueError, "Solo macchinari"):
            self.stato()

    def test_prima_le_dimenticate_e_le_vive_aspettano(self):
        vecchie = {"bene_70": "2026-11-18", "bene_71": "2026-12-07", "bene_72": "2026-12-07"}
        for c in self.catalogo:
            c["menzione"] = vecchie.get(c["id"], "2026-12-20")
        self.evento("06", citati=["bene_80"])  # citata il giorno dell'avvio: viva per cinque giorni
        a = calendario(self.stato(), self.eventi)
        primo = min(d for k, d in a.items() if k not in ("tornio", "fresa"))
        self.assertEqual({k for k, d in a.items() if d == primo}, {"bene_70", "bene_71"})
        self.assertGreaterEqual(a["bene_80"], date(2026, 12, 29))

    def test_specialista_in_rotazione_e_scorta_a_parte(self):
        for c in self.catalogo:
            c["menzione"] = "2026-12-20"
        self.catalogo[20].update(accesso="Specialista", menzione="2026-11-01")   # bene_79
        self.catalogo[21].update(accesso="Verifica", menzione="2026-11-02")      # bene_80
        self.catalogo[22].update(accesso="Scorta", menzione="2026-11-03")        # bene_81
        a = calendario(self.stato(), self.eventi)
        self.assertEqual(a["bene_79"], date(2026, 12, 25))
        self.assertEqual(a["bene_80"], date(2026, 12, 25))
        self.assertNotIn("bene_81", a)
        f = io.StringIO()
        out = csv.DictWriter(f, fieldnames=DATI)
        out.writeheader()
        out.writerows(self.catalogo)
        (self.root / "allineamenti" / "beni.csv").write_text(f.getvalue(), encoding="utf-8")
        vista = aggiorna(self.root)
        self.assertIn("## Dimenticate fuori casa", vista)
        self.assertIn("- bene_81 · Stato iniziale · ultima menzione 03/11/26", vista)
        self.assertIn("- **Scadute, da far nominare** · bene_79 · 06/11; bene_80 · 07/11; bene_81 (fuori casa) · 08/11", vista)
        self.assertIn("**Proposta per Aron** · Resto della casa, tutta la zona, 34 macchine. Scadute o in scadenza domani · bene_79, bene_80, argano, bene_63 e altre 30.", vista)
        self.assertIn("| 01/11/26 | — | 06/11/26 | Specialista |", vista)

    def test_fuori_casa_aron_va_da_solo_quando_in_casa_non_scade_niente(self):
        for c in self.catalogo:
            c["menzione"] = "2026-12-23"
        self.catalogo[22].update(accesso="Scorta", menzione="2026-11-03")        # bene_81
        f = io.StringIO()
        out = csv.DictWriter(f, fieldnames=DATI)
        out.writeheader()
        out.writerows(self.catalogo)
        (self.root / "allineamenti" / "beni.csv").write_text(f.getvalue(), encoding="utf-8")
        vista = aggiorna(self.root)
        self.assertIn("**Proposta per Aron** · Fuori casa, tutta la zona, 1 macchina. Scadute o in scadenza domani · bene_81.", vista)
        self.assertIn("Sono fuori casa: Aron ci va da solo, senza scorta.", vista)
        self.assertIn("Aron ci va da solo, senza scorta e senza aspettare un sì di Davide", vista)

    def test_service_per_zona_prima_la_terrazza_e_poi_le_restanti(self):
        for c in self.catalogo:
            c["menzione"] = "2026-12-23"
        self.catalogo[20].update(settore="Fonderia", menzione="2026-12-20")                    # bene_79, scade domani
        self.catalogo[21].update(settore="Upper forge terrace", menzione="2026-12-22")         # bene_80
        self.catalogo[22].update(menzione="2026-11-03")                                        # bene_81, resto della casa
        t = self.eventi[-1]["turno"]
        self.assertEqual(proposta(self.stato(), t), ("terrazza", ["bene_79", "bene_80"], ["bene_79"]))
        self.evento("06", citati=["bene_79"])
        b = self.stato()
        self.assertEqual(restanti(b, "terrazza", "2026-12-24_06"), ["bene_80"])
        self.assertEqual(proposta(b, "2026-12-24_06")[::2], ("casa", ["bene_81"]))
        self.evento("10", citati=["bene_81"])
        self.assertIsNone(proposta(self.stato(), "2026-12-24_10"))

    def test_senza_riscontri_la_rotazione_passa_alle_successive(self):
        vecchie = {"bene_70": "2026-11-18", "bene_71": "2026-11-19", "bene_72": "2026-12-01", "bene_73": "2026-12-02"}
        for c in self.catalogo:
            c["menzione"] = vecchie.get(c["id"], "2026-12-20")
        for d in ("24", "25"):
            for h in ("06", "10", "14", "18", "22"):
                e = {"turno": f"2026-12-{d}_{h}"}
                if h == "10":
                    e["incarichi"] = ["bene_70", "bene_71"]
                if h == "22":
                    e.update(rapporto="assente", nota="Nessuna risposta di Aron")
                self.eventi.append(e)
            if d == "24":
                self.eventi.append({"turno": "2026-12-25_02"})
        b = self.stato()
        self.assertEqual(b["bene_70"]["tentativi"], 2)
        a = calendario(b, self.eventi)
        self.assertEqual({k for k, g in a.items() if g == date(2026, 12, 26)}, {"bene_72", "bene_73"})
        self.assertGreater(a["bene_70"], date(2026, 12, 26))

    def test_ispezione_fuori_casa_con_la_scorta(self):
        self.catalogo[22]["accesso"] = "Scorta"   # bene_81
        self.evento("06")
        self.evento("10", incarichi=["bene_81"])
        self.evento("14", citati=["bene_81"], ispezioni={"bene_81": "Ruote pulite e oliate con la scorta"})
        b = self.stato()
        self.assertEqual(b["bene_81"]["controllo"], "2026-12-24_14")
        self.assertNotIn("bene_81", calendario(b, self.eventi))
        self.catalogo[23]["accesso"] = "Riservato"   # bene_82
        self.evento("18", incarichi=["bene_82"])
        with self.assertRaisesRegex(ValueError, "Accesso da verificare"):
            self.stato()

    def test_componente_nuovo_e_macchina_senza_sede(self):
        dado = dict(bene="Dado", settore="Officina", accesso="Aron", critico="0", condizione="Pronto")
        self.giro("06", nuovi={"dado": dado}, citati=["dado"])
        self.giro("10", spostati={"tornio": "Altro"}, citati=["tornio"])
        a = calendario(self.stato(), self.eventi)
        self.assertNotIn("dado", a)
        self.assertNotIn("tornio", a)

    def test_assenza_esplicita_non_diventa_presenza_o_ispezione(self):
        self.giro("06", citati=["tornio"])
        frase = "Il tornio non esiste qui"
        self.giro("10", incarichi=["tornio"], assenze={"tornio": frase})
        s = self.stato()
        self.assertEqual(s["tornio"]["menzione"], "2026-12-24_06")
        self.assertFalse(s["tornio"]["controllo"])
        self.assertNotIn("tornio", calendario(s, self.eventi))
        self.assertIn("34 in rotazione, 2 con vincoli", self.pagina.read_text())
        self.assertNotIn("Incarichi senza esito", self.pagina.read_text())
        self.giro("14", assenze={"tornio": "Tornio assente"})
        self.assertEqual(self.stato()["tornio"]["assenza"], "2026-12-24_10")
        self.assertEqual(self.pagina.read_text().count("2026-12-24_10.tornio"), 1)
        # Davide, 28 dicembre 2026: un'assenza non si chiude senza dire che fine ha fatto la macchina
        with self.assertRaisesRegex(ValueError, "senza dire che fine ha fatto tornio"):
            self.giro("18", chiarite={"tornio": "Rimesso dallo sviluppatore"})
        self.eventi.pop()
        self.assertEqual(self.stato()["tornio"]["assenza"], "2026-12-24_10")                 # il caso resta aperto
        self.giro("18", chiarite={"tornio": "Ritrovato dal tecnico in officina"}, citati=["tornio"])
        self.assertEqual((self.stato()["tornio"]["assenza"], self.stato()["tornio"]["menzione"]), ("", "2026-12-24_18"))  # vale come nominata
        self.assertIn("tornio", calendario(self.stato(), self.eventi))
        self.assertNotIn("2026-12-24_10.tornio", self.pagina.read_text())
        self.giro("22", rapporto="ricevuto", nota="Riepilogo completato",
                  assenze={"tornio": frase})
        self.assertEqual(self.stato()["tornio"]["assenza"], "2026-12-24_22")

    def test_una_macchina_persa_per_sempre_si_chiude_sospesa(self):
        self.giro("06")
        self.giro("10", assenze={"fresa": "La fresa non esiste più"})
        self.giro("14", chiarite={"fresa": "Smontata per i pezzi, non torna"}, accessi={"fresa": "Sospeso"}, nota="Fresa smontata")
        s = self.stato()
        self.assertEqual((s["fresa"]["assenza"], s["fresa"]["accesso"]), ("", "Sospeso"))

    def test_rapporto_assente_e_guasto_non_aprono_un_caso(self):
        self.giro("06")
        self.giro("10", incarichi=["tornio", "fresa"])
        self.giro("14", citati=["tornio"], guasti={"tornio": "Fermo ma presente"})
        self.giro("18")
        self.giro("22", rapporto="assente", nota="Nessuna risposta riportata")
        self.assertFalse(any(b["assenza"] for b in self.stato().values()))
        self.assertIn("Nessuna assenza esplicita", self.pagina.read_text())

    def test_senza_riga_fattuale_o_con_discordanze(self):
        self.giro("06")
        e = self.evento("10", assenze={"tornio": "Il tornio è assente"})
        (self.registri / (e["turno"] + ".md")).write_text(e["turno"] + "\nControllare il tornio")
        with self.assertRaisesRegex(ValueError, "assenze"):
            aggiorna(self.root, e)
        with self.assertRaisesRegex(ValueError, "discordanti"):
            ricostruisci(self.catalogo, self.eventi[:-1] + [dict(e, citati=["tornio"])])
        self.catalogo[0]["postazione"] = "-"
        with self.assertRaisesRegex(ValueError, "dichiarazione"):
            self.stato()

    def test_cambio_danno(self):
        self.assertEqual(dopo("2026-12-31_22"), "2027-01-01_02")


if __name__ == "__main__":
    unittest.main()


class NomiNelleCronache(unittest.TestCase):
    """Le macchine che il narratore nomina, distinte da quelle che stanno solo nelle parole del nostro ordine."""

    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "letture").mkdir()
        (self.root / "allineamenti").mkdir()
        (self.root / "allineamenti" / "nomi.csv").write_text(
            (manutenzione.RADICE / "allineamenti" / "nomi.csv").read_text(encoding="utf-8"), encoding="utf-8")
        ordine = ("Through the speaking tube tell Aron to service the motorized trip hammer on the upper forge terrace and the Mark II "
                  "Cavern Dynamo and second turbine in the cavern, his first job, and to tell you aloud at the end which he serviced.")
        scena = ('You called Aron. "Service the motorized trip hammer on the upper forge terrace and the Mark II Cavern Dynamo and second '
                 'turbine in the cavern as your first job, and report aloud at the end which you serviced," you said. Later he came back. '
                 '"No motorized trip hammer existed on the terrace and no Mark II Cavern Dynamo existed in the cavern, and I instead '
                 'inspected and oiled the eastern slope Great Turbine, Great Dynamo, and upper second steam turbine assembly," Aron said.')
        (self.root / "letture" / "2026-12-28_10.json").write_text(json.dumps({"Varrik": {
            "intestazione": "Dec 28, 2026 · Noon\n\nVarrik Deepvein has entered noon phase with the instructions " + ordine + "\n\n37m ago",
            "scene": [scena]}}), encoding="utf-8")

    def test_la_richiesta_si_distingue_dalla_risposta_del_narratore(self):
        trovate = manutenzione.nominate(self.root, "2026-12-28_10", manutenzione.modelli(self.root))
        nostre = lambda k: [f.startswith(manutenzione.RICHIESTA) for _, f in trovate[k]]
        self.assertEqual(nostre("maglio"), [True, False])   # prima la nostra richiesta, poi Aron che dice che non c'è
        self.assertEqual(nostre("mark2"), [True, False])
        self.assertEqual(nostre("turbina2"), [True, False])  # «second steam turbine» nella risposta di Aron
        self.assertEqual(nostre("centrale"), [False])        # «Great Turbine» e «Great Dynamo» sono la centrale del pendio est

    def test_le_letture_vere_del_noon_del_28(self):
        trovate = manutenzione.nominate(manutenzione.RADICE, "2026-12-28_10", manutenzione.modelli(manutenzione.RADICE))
        self.assertIn("centrale", trovate)
        self.assertTrue(any(not f.startswith(manutenzione.RICHIESTA) for _, f in trovate["turbina2"]))

