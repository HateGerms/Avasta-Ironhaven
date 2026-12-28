"""Prove della pagina «Ironhaven oggi»: i dati che il giro mantiene e i turni di notte."""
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

    def test_ogni_scorta_ha_il_gruppo(self):
        for r in P.tabelle(P.sezione(P.leggi("allineamenti/scorte.md"), "Scorte"))[0]:
            with self.subTest(voce=r["Voce"]):
                self.assertIn(r.get("Gruppo"), P.GRUPPI)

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
        self.assertEqual(sum(len(g["voci"]) for g in f["magazzino"]["gruppi"]), len(d["scorte"]))
        json.dumps(f)

    def test_ognuno_e_sulla_mappa_o_fuori(self):
        f = P.foglio(P.dati())
        self.assertEqual([p["nome"] for p in f["persone"]], P.ORDINE)
        for p in f["persone"]:
            with self.subTest(chi=p["nome"]):
                self.assertTrue(p["luogo"] in f["luoghi"] or (p["luogo"] == "" and p["posto"]))

    def test_chi_e_fuori_dalle_mura_resta_senza_luogo_col_posto_scritto(self):
        d = P.dati()
        d["lettura"]["Nyx"] = {**d["lettura"]["Nyx"], "luogo": "Box canyon, two hours north"}
        nyx = P.foglio(d)["persone"][1]
        self.assertEqual((nyx["luogo"], nyx["posto"]), ("", "Box canyon, two hours north"))

    def test_ogni_messaggio_da_mandare_e_nei_dati(self):
        d = P.dati()
        pronti = [P.piano_testo(c["testo"]) for c in d["ratiba"] if c["tipo"] == "da mandare" and c["testo"]]
        self.assertEqual(P.foglio(d)["ratiba"]["messaggi"], pronti)

    def test_un_guasto_si_dice_e_non_passa(self):
        f = P.foglio(P.dati())
        f["persone"][0]["luogo"] = "luna"
        f["obiettivi"][0]["scena"] = "dipinto-che-non-c-e"
        f["prossimo"]["giro"] = "domani"
        self.assertEqual(len(P.controlla(f)), 3)

    def test_la_pagina_fissa_ha_i_suoi_pezzi(self):
        h = (P.PAGINA / "index.html").read_text(encoding="utf-8")
        for f in ["pagina.css", "pagina.js"] + re.findall(r'src="(arte/[^"]+)"', h):
            self.assertTrue((P.PAGINA / f).is_file(), f)
        js = (P.PAGINA / "pagina.js").read_text(encoding="utf-8")
        for i in set(re.findall(r"\$\('([\w-]+)'\)", js)) - {"dati"}:
            self.assertIn(f'id="{i}"', h, f"pagina.js cerca #{i}, che in index.html non c'è")
        self.assertIn("Ironhaven oggi", P.unica(P.foglio(P.dati())))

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
