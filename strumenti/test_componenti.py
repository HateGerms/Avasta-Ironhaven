import csv
import json
from pathlib import Path
import tempfile
import unittest

import componenti as c


def prepara(cartella, righe, eventi=()):
    radice = Path(cartella)
    (radice / "allineamenti").mkdir()
    with open(radice / c.CATALOGO, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(c.CAMPI)
        w.writerows(righe)
    (radice / c.DIARIO).write_text("".join(json.dumps(e, ensure_ascii=False) + "\n" for e in eventi), encoding="utf-8")
    return radice


RIGHE = [
    ("a", "Baldrik", "Motori", "four small, heavy cylindrical motors"),
    ("b", "Baldrik", "Controlli", "rectangular control-unit module"),
    ("c", "Baldrik", "Cavi", "short Niobium conduit lengths"),
    ("d", "Baldrik", "Sensori", "intact sensor sub-panel | prova"),
    ("bussola", "Varrik", "Sensori", "small alien compass"),
]


class TestComponenti(unittest.TestCase):
    def test_prima_i_mai_esaminati_poi_i_piu_vecchi(self):
        eventi = [{"turno": "2026-12-27_02", "esaminati": {"a": "lucidati e girano liberi", "b": "nessun segno di usura"}}]
        with tempfile.TemporaryDirectory() as d:
            radice = prepara(d, RIGHE, eventi)
            cat, ev = c.catalogo(radice), c.diario(radice)
            self.assertEqual([r["id"] for r in c.prossimi(cat, ev, "Baldrik")], ["c", "d", "a"])
            self.assertEqual([r["id"] for r in c.prossimi(cat, ev, "Varrik")], ["bussola"])

    def test_componente_passato_a_gundren_esce_dalla_rotazione(self):
        with tempfile.TemporaryDirectory() as d:
            radice = prepara(d, [("a", "Gundren", "Energia", "one sealed power-cell block"), *RIGHE[1:]])
            cat, ev = c.catalogo(radice), c.diario(radice)
            self.assertNotIn("a", [r["id"] for r in c.prossimi(cat, ev, "Baldrik", 9)])
            self.assertIn("| one sealed power-cell block | Gundren |", c.vista(cat, ev))

    def test_evento_aggiunto_e_pagina_allineata(self):
        with tempfile.TemporaryDirectory() as d:
            radice = prepara(d, RIGHE)
            c.aggiorna(radice, {"turno": "2026-12-27_02", "esaminati": {"c": "condotti lucidi senza crepe"}})
            self.assertEqual(len(c.diario(radice)), 1)
            c.aggiorna(radice, controlla=True)
            pagina = (radice / c.VISTA).read_text(encoding="utf-8")
            self.assertIn("condotti lucidi senza crepe", pagina)
            self.assertIn("intact sensor sub-panel \\| prova", pagina)
            (radice / c.VISTA).write_text("toccata a mano", encoding="utf-8")
            with self.assertRaises(ValueError):
                c.aggiorna(radice, controlla=True)

    def test_ripetizione_identica_innocua_e_dati_diversi_respinti(self):
        e = {"turno": "2026-12-27_02", "esaminati": {"a": "lucidati e girano liberi"}}
        with tempfile.TemporaryDirectory() as d:
            radice = prepara(d, RIGHE)
            c.aggiorna(radice, e)
            c.aggiorna(radice, dict(e))
            self.assertEqual(len(c.diario(radice)), 1)
            with self.assertRaises(ValueError):
                c.aggiorna(radice, {"turno": "2026-12-27_02", "esaminati": {"b": "un esito diverso dal primo"}})

    def test_errori_dell_evento(self):
        with tempfile.TemporaryDirectory() as d:
            radice = prepara(d, RIGHE, [{"turno": "2026-12-28_02", "esaminati": {"a": "lucidati e girano liberi"}}])
            casi = [
                {"turno": "2026-12-29_02", "esaminati": {"zz": "componente che non esiste"}},
                {"turno": "2026-12-29_02", "esaminati": {"a": "troppo corto"[:5]}},
                {"turno": "2026-12-29_03", "esaminati": {"a": "turno con ora sbagliata"}},
                {"turno": "2026-12-27_02", "esaminati": {"a": "turno prima dell'ultimo"}},
                {"turno": "2026-12-29_02", "esaminati": {}},
                {"turno": "2026-12-29_02", "esaminati": {"a": "chiave non ammessa"}, "extra": 1},
            ]
            for e in casi:
                with self.subTest(e=e), self.assertRaises(ValueError):
                    c.aggiorna(radice, e)

    def test_catalogo_errato(self):
        for righe in ([RIGHE[0], RIGHE[0]], [("A b", "Baldrik", "Motori", "x")], [("x", "Gromm", "Motori", "y")]):
            with self.subTest(righe=righe), tempfile.TemporaryDirectory() as d:
                with self.assertRaises(ValueError):
                    c.catalogo(prepara(d, righe))

    def test_nomi_pronti_per_i_blocchi(self):
        cat = c.catalogo()
        for r in cat:
            with self.subTest(id=r["id"]):
                self.assertRegex(c.nel_blocco(r), r"^[A-Za-z0-9 .,'!?]+$")
        volt = next(r for r in cat if r["id"] == "volt")
        self.assertTrue(c.nel_blocco(volt).startswith("the sealed alien power cell block"))
        self.assertEqual(c.nel_blocco({"id": "x", "nome": "one unpowered auxiliary power-cell block (shared with Gromm)"}),
                         "one unpowered auxiliary power cell block shared with Gromm")

    def test_i_pezzi_montati_non_si_propongono(self):
        cat = c.catalogo()
        self.assertTrue(c.MONTATI <= {r["id"] for r in cat})
        proposti = {r["id"] for r in c.prossimi(cat, [], "Baldrik", n=len(cat))}
        self.assertFalse(proposti & c.MONTATI)
        self.assertIn("motore_denso", proposti)

    def test_il_volt_non_si_propone_piu(self):
        # Davide, 30 dicembre 2026, 15:23: il Volt non esiste più, ci si ferma.
        cat = c.catalogo()
        for chi in c.PER_SERA:
            self.assertNotIn("volt", {r["id"] for r in c.prossimi(cat, [], chi, n=len(cat))})

    def test_catalogo_e_pagina_del_repo(self):
        cat = c.catalogo()
        # Dal Pre-dawn del 28 dicembre anche il Volt è di Baldrik.
        self.assertTrue(any(r["id"] == "volt" and r["chi"] == "Baldrik" for r in cat))
        c.aggiorna(controlla=True)


if __name__ == "__main__":
    unittest.main()
