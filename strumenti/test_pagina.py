"""Prove della pagina «Atlas oggi»: i dati che il giro mantiene e i turni di notte."""
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest

import pagina as P


class Dati(unittest.TestCase):
    def test_ogni_pezzo_ha_il_segno(self):
        for mm in re.finditer(r"(?m)^## (\d+)\. (.+)$", P.leggi("allineamenti/progetti.md")):
            corpo = P.sezione(P.leggi("allineamenti/progetti.md"), f"{mm.group(1)}. {mm.group(2)}")
            for r in (P.tabelle(corpo) or [[]])[0]:
                with self.subTest(progetto=mm.group(2), pezzo=r["Pezzo"]):
                    self.assertTrue(r["Stato"].startswith(tuple(P.SEGNI)), "lo Stato comincia con ✅ 🔄 ⬜ ⏸️ o ⏹️")

    def test_la_riga_vuota_non_spezza_la_tabella(self):
        t = P.tabelle("| A | B |\n|---|---|\n| 1 | 2 |\n\n| 3 | 4 |\n\nfine\n\n| C |\n|---|\n| 5 |\n")
        self.assertEqual([[r.get("A") for r in t[0]], [r.get("C") for r in t[1]]], [["1", "3"], ["5"]])


class Pagina(unittest.TestCase):
    def setUp(self):
        self.vera, self.finta = P.RADICE, Path(tempfile.mkdtemp())
        for c in ("allineamenti", "registri", "letture", "piani"):
            shutil.copytree(self.vera / c, self.finta / c)
        for f in ("stato.md", "attese.md"):
            shutil.copy(self.vera / f, self.finta / f)
        P.RADICE = self.finta

    def tearDown(self):
        P.RADICE = self.vera
        shutil.rmtree(self.finta)

    def fino_a(self, turno, piano):
        """Riporta la copia al momento dopo quel turno, con quell'ultimo piano."""
        for c, ultimo in (("registri", turno), ("letture", turno), ("piani", piano)):
            for f in (self.finta / c).iterdir():
                if P.TURNO.fullmatch(f.stem) and f.stem > ultimo:
                    f.unlink()
        return P.dati()

    def test_oggi(self):
        d = P.dati()
        f = P.foglio(d)
        self.assertEqual(P.controlla(f), [])
        self.assertEqual(len(f["turni"]), 6)
        self.assertEqual(len(f["attese"]), len(d["attese"]))
        self.assertEqual(f["macchine"]["tutte"], len(P.m.seguite(d["beni"])))
        json.dumps(f)

    def test_ogni_messaggio_da_mandare_e_nei_dati(self):
        d = P.dati()
        pronti = [P.messaggio(c["testo"]) for c in d["ratiba"] if c["tipo"] == "da mandare" and c["testo"]]
        self.assertEqual(P.foglio(d)["ratiba"]["messaggi"], pronti)
        self.assertEqual(P.messaggio("Hi Ratiba, one thing.<br><br>**Account:** HateBugs<br>- Where: terrace"),
                         "Hi Ratiba, one thing.\n\n**Account:** HateBugs\n- Where: terrace")

    def test_una_macchina_non_trovata_porta_la_sua_segnalazione(self):
        d = P.dati()
        k = next(iter(P.m.seguite(d["beni"])))
        d["beni"][k]["assenza"] = "2026-12-28_10"
        voce = next(v for v in P.macchine(d, [dict(chiave=k, tipo="mandato")])["voci"] if v["nome"] == d["beni"][k]["bene"])
        self.assertEqual((voce["stato"], voce["ratiba"], voce["dettaglio"]), ("assente", "mandato", "Aron non la trova: Noon del 28 dicembre"))

    def test_un_passo_dice_quando(self):
        dopo = "2026-12-28_18"
        self.assertEqual(P.momento('Baldrik, Afternoon del 28: "x". Evening del 28: si montano', False, dopo), ("2026-12-28_18", "Evening del 28"))
        self.assertEqual(P.momento("Afternoon del 28: imbullonato. Evening: lo provano", True, dopo), ("2026-12-28_14", "Afternoon del 28"))
        self.assertEqual(P.momento("Da fare", False, dopo), ("", ""))
        self.assertEqual(P.momento("Pre-dawn del 1: collaudo", False, "2026-12-31_22"), ("2027-01-01_02", "Pre-dawn del 1"))
        p = P.passo(dict(nome="Montaggio", segno="adesso", testo='Baldrik, Afternoon del 28: "x". Evening del 28: si montano i pezzi; poi la prova'), dopo)
        self.assertEqual((p["turno"], p["corto"]), ("2026-12-28_18", "Si montano i pezzi"))
        f = P.passo(dict(nome="Radiatore", segno="fatto", testo="Afternoon del 28: imbullonato sul telaio; 3,5 litri"), dopo)
        self.assertEqual((f["turno"], f["corto"]), ("2026-12-28_14", "Imbullonato sul telaio"))

    def test_un_attesa_dice_che_cosa_ci_si_aspetta_dal_turno_che_arriva(self):
        d = self.fino_a("2026-12-28_14", "2026-12-28_14")
        d["attese"] = [dict(titolo="Forno dei vasi", chi="Vera", origine="Kacia", turno="2026-12-28_22",
                            testo="Spento al Noon del 28 ([registro](registri/x.md)). Evening del 28: Vera lo scarica; poi i mattoni."),
                       dict(titolo="Centrale", chi="", origine="", turno="2026-12-30_14", testo="un controllo ogni tanto")]
        forno, centrale = P.foglio(d)["attese"]
        self.assertEqual((forno["entro"], forno["prossimo"], forno["corto"], forno["finora"]),
                         ("Entro la Midnight del 28 dicembre", True, "Vera lo scarica", "Spento al Noon del 28."))
        self.assertEqual((centrale["prossimo"], centrale["corto"]), (False, "Un controllo ogni tanto"))

    def test_chi_non_riesce_ha_la_frase_da_sapere(self):
        riga = {"Chi": "Vera", "Ordine": "Forno", "Numeri": "—", "Segno": "⚠️", "Che cosa è successo": "Sala la carne. **Il forno non compare.** Poi dorme"}
        self.assertEqual(P.esito(riga)["nota"], "Il forno non compare.")
        self.assertEqual((P.esito(riga)["richiesta"], P.esito(riga, "Guarda il forno.")["richiesta"]), ("Forno", "Guarda il forno."))
        self.assertEqual(P.esito({**riga, "Segno": "✅"})["nota"], "")
        senza = {**riga, "Che cosa è successo": "Fondo e collo forgiati; restano cianfrinatura e prova ad acqua. Poi dorme"}
        self.assertEqual(P.esito(senza)["nota"], "Restano cianfrinatura e prova ad acqua")

    def test_un_guasto_si_dice_e_non_passa(self):
        f = P.foglio(P.dati())
        f["prossimo"]["giro"] = "domani"
        f["scala"][0]["pezzi"][0]["segno"] = "forse"
        f["macchine"]["voci"][0]["stato"] = "rotta"
        self.assertEqual(len(P.controlla(f)), 3)

    # --- dopo il secondo controllo di ChatGPT, 28 dicembre 2026 ---

    def test_un_giro_interrotto_non_aggiorna_la_pagina(self):
        d = P.dati()
        ultimo = sorted(f.stem for f in (self.finta / "registri").iterdir() if P.TURNO.fullmatch(f.stem))[-1]
        # c'è già il piano del turno dopo, ma non il suo registro: il giro si è fermato a metà
        dopo = (P.datetime.strptime(ultimo, "%Y-%m-%d_%H") + P.timedelta(hours=4)).strftime("%Y-%m-%d_%H")
        nuovo = P.spunte.nuovo(dopo, {n: ["Work."] * len(P.spunte.destinazioni(dopo)) for n in P.ORDINE})
        (self.finta / "piani" / f"{dopo}.json").write_text(json.dumps(nuovo), encoding="utf-8")
        d = P.dati()
        guasti = P.controlla(P.foglio(d), d["piano"])
        self.assertTrue(any("manca il registro di un turno" in g for g in guasti), guasti)

    def test_ordini_non_riletti_non_vanno_sulla_pagina(self):
        d = P.dati()
        self.assertEqual(P.controlla(P.foglio(d), d["piano"]), [])
        d["piano"]["riletti"]["Nyx"] = []
        guasti = P.controlla(P.foglio(d), d["piano"])
        self.assertEqual(len(guasti), 1)
        self.assertIn("Nyx casella 1: da rileggere dal sito", guasti[0])

    def test_in_breve_piu_corto_non_rompe_la_pagina(self):
        d = self.fino_a("2026-12-27_22", "2026-12-27_22")
        d["piano"]["in_breve"] = {n: v[:1] for n, v in d["piano"]["in_breve"].items()}
        f = P.foglio(d)
        self.assertEqual([o["it"] for o in f["persone"][0]["ordini"]][1], "")
        self.assertEqual(len(f["persone"][0]["ordini"]), 2)

    def test_una_domanda_per_ratiba_senza_messaggio_resta_in_cima(self):
        d = P.dati()
        d["aspettano"] = (["Messaggio a Ratiba: una domanda nuova, ancora senza testo."], [])
        d["ratiba"] = [c for c in d["ratiba"] if c["tipo"] != "da mandare"]
        f = P.foglio(d)
        self.assertEqual(f["ratiba"]["messaggi"], [])
        self.assertEqual(len(f["tocca"]), 1)

    def test_la_pagina_fissa_ha_i_suoi_pezzi(self):
        h = (P.PAGINA / "index.html").read_text(encoding="utf-8")
        js = (P.PAGINA / "pagina.js").read_text(encoding="utf-8")
        self.assertTrue((P.PAGINA / "pagina.css").is_file())
        for i in set(re.findall(r"\$\('([\w-]+)'\)", js)) - {"dati"}:
            self.assertIn(f'id="{i}"', h, f"pagina.js cerca #{i}, che in index.html non c'è")
        self.assertIn("Atlas oggi", P.unica(P.foglio(P.dati())))

    def test_la_pagina_si_installa_come_app(self):
        h = (P.PAGINA / "index.html").read_text(encoding="utf-8")
        self.assertIn('<link rel="manifest" href="manifest.webmanifest">', h)
        m = json.loads((P.PAGINA / "manifest.webmanifest").read_text(encoding="utf-8"))
        self.assertEqual((m["name"], m["display"], m["start_url"], m["scope"]), ("Atlas oggi", "standalone", "./", "./"))
        self.assertEqual(sorted(i["sizes"] for i in m["icons"]), ["192x192", "512x512", "512x512"])
        for i in m["icons"]:
            self.assertTrue((P.PAGINA / i["src"]).is_file(), i["src"])
        self.assertTrue((P.PAGINA / "sw.js").is_file())
        self.assertIn("serviceWorker?.register('sw.js')", (P.PAGINA / "pagina.js").read_text(encoding="utf-8"))
        unica = P.unica(P.foglio(P.dati()))
        self.assertNotIn("manifest.webmanifest", unica)
        self.assertNotIn("icona-192.png", unica)

    def test_dopo_la_midnight_arrivano_due_turni(self):
        d = self.fino_a("2026-12-27_22", "2026-12-27_22")
        f = P.foglio(d)
        self.assertEqual([x["id"] for x in f["turni"] if x["arriva"]], ["2026-12-28_02", "2026-12-28_06"])
        self.assertEqual(len([x for x in f["turni"] if not x["arriva"]]), 4)
        self.assertEqual((f["prossimo"]["quando"], f["prossimo"]["giro"]), ("2026-12-28T02:00:00+00:00", "2026-12-28T02:35:00+00:00"))
        self.assertEqual(P.controlla(f), [])

    def test_dopo_il_predawn_resta_il_morning(self):
        d = self.fino_a("2026-12-28_02", "2026-12-27_22")
        piano = json.loads((self.finta / "piani/2026-12-27_22.json").read_text(encoding="utf-8"))
        self.assertEqual(d["prossimi"], [(1, "2026-12-28_06")])
        durin = P.foglio(d)["persone"][-1]
        self.assertEqual([(o["turno"], o["en"]) for o in durin["ordini"]], [("2026-12-28_06", piano["testi"]["Durin"][1])])


class SuGit(unittest.TestCase):
    def test_dati_json_e_quello_dei_file_del_giro(self):
        scritto = json.loads((P.PAGINA / "dati.json").read_text(encoding="utf-8"))
        self.assertEqual(scritto, json.loads(json.dumps(P.foglio(P.dati()))), "rifare con: python3 strumenti/pagina.py")


if __name__ == "__main__":
    unittest.main()
