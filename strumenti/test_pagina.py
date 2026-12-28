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
        h = P.pagina(d)
        self.assertEqual(h.count('role="tab"'), 6)
        self.assertEqual(h.count('class="voce scorta"'), len(d["scorte"]))
        self.assertEqual(h.count('aria-selected="true"'), 1)

    def test_ognuno_ha_la_sua_scheda_ed_e_sulla_mappa_o_fuori(self):
        d = P.dati()
        h, (figura, altrove) = P.pagina(d), P.mappa(d)
        for n in P.ORDINE:
            with self.subTest(chi=n):
                self.assertEqual(h.count(f'id="scheda-{n}"'), 1)
                self.assertEqual(figura.count(f'data-chi="{n}"') + sum(x.startswith(n + ",") for x in altrove), 1)

    def test_chi_e_fuori_dalle_mura_si_legge_sotto_la_mappa(self):
        d = P.dati()
        d["lettura"]["Nyx"] = {**d["lettura"]["Nyx"], "luogo": "Box canyon, two hours north"}
        self.assertIn("Fuori dalla mappa: Nyx, Box canyon, two hours north.", P.pagina(d))

    def test_ogni_messaggio_da_mandare_si_copia(self):
        d = P.dati()
        pronti = [c for c in d["ratiba"] if c["tipo"] == "da mandare" and c["testo"]]
        h = P.pagina(d)
        self.assertEqual(h.count("data-copia="), len(pronti))
        for c in pronti:
            self.assertIn(P.e(P.piano_testo(c["testo"])), h)

    def test_i_dipinti_ci_sono(self):
        for f in re.findall(r'src="(arte/[^"]+)"', P.pagina(P.dati())):
            self.assertTrue((P.QUI / f).is_file(), f)

    def test_dopo_la_midnight_arrivano_due_turni(self):
        d = self.fino_a("2026-12-27_22", "2026-12-27_22")
        self.assertEqual([x for _, x in d["prossimi"]], ["2026-12-28_02", "2026-12-28_06"])
        self.assertEqual(len(d["passati"]), 4)
        self.assertIn('data-turno="2026-12-28T02:00:00+00:00" data-giro="2026-12-28T02:35:00+00:00"', P.pagina(d))

    def test_dopo_il_predawn_resta_il_morning(self):
        d = self.fino_a("2026-12-28_02", "2026-12-27_22")
        piano = json.loads((self.finta / "piani/2026-12-27_22.json").read_text(encoding="utf-8"))
        self.assertEqual(d["prossimi"], [(1, "2026-12-28_06")])
        self.assertIn(P.e(piano["testi"]["Durin"][1]), P.pagina(d))


if __name__ == "__main__":
    unittest.main()
