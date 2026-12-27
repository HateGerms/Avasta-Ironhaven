"""Simulazioni locali con dati fittizi. Nessun collegamento a browser o servizi."""
from copy import deepcopy
import unittest

from check import ORDINE
from gear import confronta, impronte, verifica_ripresa
from giro import crea
from bilancio import analizza, bilancio, efficienza, finestra, descrivi


class TestGear(unittest.TestCase):
    def setUp(self):
        self.t = "2026-12-24_06"
        self.a = {n: dict(turno=self.t, nome=n, completo=True, voci=["Apple x2","Basket"]) for n in ORDINE}
        self.b = deepcopy(self.a)

    def test_equivalenza_spazi(self):
        self.b["Vera"]["voci"] = [" Apple   x2 ", "Basket"]
        self.assertEqual(confronta(self.t, self.a, self.b)["Vera"], ["Apple x2", "Basket"])

    def test_singola_quantita_diversa_blocca_il_piano(self):
        self.b["Nyx"]["voci"][0] = "Apple x3"
        with self.assertRaisesRegex(ValueError, "Nyx"):
            crea(self.t, {n:["",""] for n in ORDINE}, [], {}, self.a, self.b)

    def test_manca_personaggio(self):
        del self.b["Drogath"]
        with self.assertRaises(ValueError):
            confronta(self.t, self.a, self.b)

    def test_ripetizione_stessa_lettura(self):
        with self.assertRaises(ValueError):
            confronta(self.t, self.a, self.a)
        with self.assertRaises(ValueError):
            confronta(self.t, self.a, dict(self.a))

    def test_incomplete_o_altro_turno(self):
        for v in (dict(completo=False), dict(turno="2026-12-24_02"), dict(nome="Nyx"),
                  dict(voci=["Loading..."]), dict(voci=[""]), dict(voci=[]), dict(voci=["…"])):
            with self.subTest(v=v):
                dati = deepcopy(self.a)
                dati["Durin"].update(v)
                with self.assertRaises(ValueError):
                    confronta(self.t, dati, deepcopy(dati))

    def test_vuoto_dichiarato(self):
        for s in (self.a,self.b):
            s["Iris"].update(voci=[],vuoto_esplicito=True)
        self.assertEqual(confronta(self.t,self.a,self.b)["Iris"], [])

    def test_ripresa_rileva_cambiamento(self):
        p = dict(turno=self.t, gear=impronte(confronta(self.t,self.a,self.b)))
        self.assertTrue(verifica_ripresa(p,self.a,self.b))
        for s in (self.a,self.b):
            s["Gromm"]["voci"] = ["Apple x1"]
        with self.assertRaisesRegex(ValueError, "Gromm"):
            verifica_ripresa(p,self.a,self.b)


class TestBilancio(unittest.TestCase):
    def setUp(self):
        self.m = "2027-01-01_06"
        self.chiavi = finestra(self.m)
        self.registri = {}
        for t in self.chiavi:
            self.registri[t] = (f"## Esiti {t}\n\n| Personaggio | Esito | Cause | Fatti e rimedio |\n"
                                "| --- | --- | --- | --- |\n" +
                                "".join(f"| {n} | pieno | — | Fatto |\n" for n in ORDINE)
                                + f"\n## Efficienza {t}\n| Personaggio | Punti | Motivo |\n| --- | --- | --- |\n"
                                + "".join(f"| {n} | 2 | Sblocca spazio in dispensa |\n" for n in ORDINE)
                                + "\n## Altro\n\n| Vera | fallito | A | Fuori tabella |\n")

    def test_finestra_annuale(self):
        self.assertEqual(self.chiavi[0], "2026-12-31_10")
        self.assertEqual(self.chiavi[-2:], ["2027-01-01_02",self.m])
        with self.assertRaises(ValueError):
            finestra("2027-01-01_10")

    def test_nessun_doppio_conteggio(self):
        self.registri["2026-12-31_06"] = self.registri[self.m]
        b = bilancio(self.m,self.registri)
        self.assertEqual(b["esiti"]["pieno"],66)
        self.assertEqual(b["cause"],{})
        self.assertEqual(b,bilancio(self.m,self.registri))

    def test_cause_multiple_e_ignote(self):
        self.registri[self.m] = self.registri[self.m].replace(
            "Vera | pieno | —", "Vera | con difetto | A, B").replace("Nyx | pieno | —", "Nyx | parziale | ?")
        b = bilancio(self.m,self.registri)
        self.assertEqual(b["esiti"]["pieno"],64)
        self.assertEqual(sum(b["esiti"].values()),66)
        self.assertEqual(b["cause"],{"A":1,"B":1})
        self.assertEqual(len(b["casi"]),2)

    def test_registro_incompleto(self):
        del self.registri[self.m]
        b = bilancio(self.m,self.registri)
        self.assertEqual(b["mancanti"],[self.m])
        self.assertIn("parziale",descrivi(b))
        self.assertEqual(b["esiti"]["pieno"],55)

    def test_riga_anomala(self):
        for errore in ("Nyx | pieno | —", "Vera | fallito | E", "Vera | pieno | A",
                       "Vera | fallito | B,B", "Vera | dubbio | ?"):
            with self.assertRaises(ValueError):
                analizza(self.registri[self.m].replace("Vera | pieno | —",errore), self.m)

    def test_efficienza_separata_dagli_esiti(self):
        self.registri[self.m] = (self.registri[self.m].replace("Vera | 2 |", "Vera | 0 |")
                                 .replace("Julia | 2 |", "Julia | 1 |").replace("Nyx | 2 |", "Nyx | ? |"))
        b = bilancio(self.m, self.registri)
        self.assertEqual(b["esiti"]["pieno"], 66)
        self.assertEqual(b["efficienza"], {"2": 63, "1": 1, "0": 1, "?": 1})
        self.assertIn("127/130 punti", descrivi(b))
        self.assertEqual(len(b["rivedere"]), 3)

    def test_scelte_incerte_senza_denominatore_fittizio(self):
        b = bilancio(self.m, {self.m: self.registri[self.m].replace(" | 2 |", " | ? |")})
        self.assertIn("nessuna scelta valutabile", descrivi(b))
        self.assertNotIn("0/0", descrivi(b))

    def test_efficienza_mancante_doppia_o_errata(self):
        self.assertEqual(efficienza("", "2026-12-26_14"), {})
        t = self.registri[self.m]
        for x in ("", t + t, t.replace("Vera | 2", "Vera | 3"), t.replace("Vera | 2", "Nyx | 2"),
                  t.replace("Sblocca spazio in dispensa", "Ok")):
            with self.assertRaisesRegex(ValueError, "efficienza"):
                efficienza(x, self.m)

    def test_raccordo_unico(self):
        testo = "| [Pre-dawn del 24](dati.md) | 11 | 0 | 0 | 0 | 0 | 767/863 |"
        self.assertEqual(analizza(testo, "2026-12-24_02")[0]["pieno"],11)
        with self.assertRaises(ValueError):
            analizza(testo+"\n"+testo, "2026-12-24_02")


if __name__ == "__main__":
    unittest.main()
