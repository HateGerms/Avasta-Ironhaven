"""Simulazioni isolate per il giro di manutenzione. Nessuna chiamata di rete."""
import csv
from datetime import date
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from manutenzione import (AVVIO, DATI, PRIMO, aggiorna, calendario, dopo, ricostruisci, unici)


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
            k = {59: "banco_cuoio", 60: "rast_cuoio", 61: "argano", 62: "riservato"}.get(i, f"bene_{i}")
            self.catalogo.append(dict(zip(DATI, (k, "Cuoio" if i <= 60 else "Officina", k, str(i),
                                      "?", "Riservato" if i == 62 else "Aron",
                                      "1" if i == 61 else "0", "Stato iniziale"))))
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
        if "rapporto" in e:
            righe.append(f"Rapporto Aron [{e['rapporto']}] {e['nota']}")
        (self.registri / (e["turno"] + ".md")).write_text("\n".join(righe), encoding="utf-8")
        return aggiorna(self.root, e)

    def stato(self):
        return ricostruisci(self.catalogo, self.eventi)

    def test_primo_settore_e_copertura(self):
        a = calendario(self.stato(), self.eventi)
        self.assertEqual({k for k in a if a[k] == AVVIO}, {"banco_cuoio", "rast_cuoio"})
        self.assertNotIn("riservato", a)
        self.assertEqual(len(a), 35)
        self.assertEqual(a["argano"], date(2026, 12, 25))

    def test_menzione_delega_e_ispezione_sono_distinte(self):
        self.giro("06", citati=["banco_cuoio"])
        self.giro("10", incarichi=["banco_cuoio", "rast_cuoio"])
        self.assertEqual(self.stato()["banco_cuoio"]["menzione"], "2026-12-24_06")
        self.assertFalse(self.stato()["banco_cuoio"]["controllo"])
        self.giro("14", citati=["banco_cuoio"], ispezioni={"banco_cuoio": "Il banco è stabile"})
        self.giro("18", citati=["banco_cuoio"])
        s = self.stato()
        self.assertEqual(s["banco_cuoio"]["menzione"], "2026-12-24_18")
        self.assertEqual(s["banco_cuoio"]["controllo"], "2026-12-24_14")
        self.assertFalse(s["rast_cuoio"]["controllo"])
        self.assertTrue(s["rast_cuoio"]["incarico"])
        self.assertGreater(calendario(s, self.eventi)["banco_cuoio"], AVVIO)
        self.giro("22", rapporto="parziale", nota="Rastrelliere ancora da verificare")
        self.assertEqual(calendario(self.stato(), self.eventi)["rast_cuoio"], date(2026, 12, 25))
        self.assertEqual(aggiorna(self.root, controlla=True), self.pagina.read_text(encoding="utf-8"))

    def test_mancata_risposta(self):
        self.giro("06")
        self.giro("10", incarichi=["banco_cuoio"])
        self.giro("14")
        self.giro("18")
        with self.assertRaises(ValueError):
            self.giro("22")
        self.eventi.pop()
        self.giro("22", rapporto="assente", nota="Nessuna risposta nel resoconto")
        self.assertTrue(self.stato()["banco_cuoio"]["incarico"])
        self.assertEqual(self.stato()["banco_cuoio"]["condizione"], "Stato iniziale")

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
        self.giro("10", incarichi=["banco_cuoio"])
        e = self.evento("14", citati=["banco_cuoio"], ispezioni={"banco_cuoio": "Il banco è stabile"})
        (self.registri / (e["turno"]+".md")).write_text(e["turno"] + "\nAron deve controllare il banco.")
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
        nuovo = dict(bene="Carrello", settore="Officina", accesso="Aron", critico="0", condizione="Pronto")
        self.giro("06", nuovi={"carrello": nuovo}, citati=["carrello"])
        self.giro("10", citati=["carrello"], spostati={"carrello": "Cuoio"})
        self.assertEqual(self.stato()["carrello"]["settore"], "Cuoio")
        self.assertIn("carrello", calendario(self.stato(), self.eventi))
        self.giro("14", accessi={"carrello": "Missione"}, nota="Partito con la squadra")
        self.assertNotIn("carrello", calendario(self.stato(), self.eventi))

    def test_stato_e_vista_non_allineati(self):
        (self.root / "stato.md").write_text("**Ultimo turno verificato** · 2026-12-24_06")
        with self.assertRaisesRegex(ValueError, "allineati"):
            aggiorna(self.root, controlla=True)
        self.giro("06")
        aggiorna(self.root, controlla=True)
        self.pagina.write_text("Modifica esterna")
        with self.assertRaisesRegex(ValueError, "Ricalcolare"):
            aggiorna(self.root, controlla=True)

    def test_richiamo_unico_e_localizzato(self):
        p = self.root / "attese.md"
        self.assertIn("banco_cuoio", p.read_text())
        self.giro("06")
        self.giro("10", citati=["banco_cuoio"], ispezioni={"banco_cuoio": "Il banco è stabile"})
        self.assertIn("Ultima verifica 24/12/26 · 10 in Cuoio.", p.read_text())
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
                    e["incarichi"] = ["banco_cuoio", "rast_cuoio"]
                if h == "22":
                    e.update(rapporto="assente", nota="Da verificare sul posto")
                self.eventi.append(e)
            if d == "24":
                self.eventi.append({"turno": "2026-12-25_02"})
        b = self.stato()
        self.assertEqual(b["banco_cuoio"]["tentativi"], 2)
        self.assertFalse(b["banco_cuoio"]["controllo"])
        self.assertEqual(calendario(b, self.eventi)["argano"], date(2026, 12, 26))

    def test_cambio_danno(self):
        self.assertEqual(dopo("2026-12-31_22"), "2027-01-01_02")


if __name__ == "__main__":
    unittest.main()
