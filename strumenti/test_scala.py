"""Prove isolate della scala. Non serve un account e non si usa la partita."""
import json
from pathlib import Path
from unittest import TestCase
from copy import deepcopy

import giro
import scala
import test_strategie
from supporto_scala import prepara_scala, letti, registro


def modello():
    esempio = Path(__file__).with_name("scala.md").read_text().split("```json\n")[1].split("```")[0]
    return json.loads(esempio)["scheda"]


def evento(t, **esiti):
    registro(t, esiti)
    return dict(turno=t, esiti=esiti)


def seconda():
    s = modello()
    s["passi"].append(dict(id="21.2", pezzo="Coperchio", funzione="Riparare la frutta", base="Legno in deposito",
                           dopo=["21.1"], chi="Julia", quando="Dopo aver misurato la cassetta",
                           prova="Chiusura regolare"))
    return s


class Scala(TestCase):
    def setUp(self):
        prepara_scala(self)
        self.t = "2026-12-24_10"

    def test_scheda_breve_e_doppia_lettura(self):
        scala.scheda("21", modello())
        d, md = scala.leggi()
        self.assertIn("21.1 Cassetta", md)
        self.assertIn("Stato e fonte", md)
        self.assertEqual(len(scala.rilettura(d["turno"], letti())), 2)
        self.assertNotIn("21.2", md)

    def test_mancano_risorse_o_prova_o_responsabile(self):
        for campo in list(modello()):
            s = modello()
            del s[campo]
            with self.subTest(campo=campo), self.assertRaises(ValueError):
                scala.scheda("21", s)
        for campo in modello()["passi"][0]:
            s = modello()
            del s["passi"][0][campo]
            with self.subTest(campo=campo), self.assertRaises(ValueError):
                scala.scheda("21", s)
        with self.assertRaises(ValueError):
            scala.scheda("21", dict(modello(), responsabile="Assente"))

    def test_ciclo_duplice_o_prova_inventata(self):
        for errore in [{"dopo": ["21.2"]}, {"id": "21.1"}, {"esito": {"stato": "pronto"}}]:
            s = seconda()
            s["passi"][1].update(errore)
            with self.assertRaises(ValueError):
                scala.scheda("21", s)

    def test_due_risultati_un_turno_anche_se_in_ordine_inverso(self):
        scala.scheda("21", seconda())
        e = evento(self.t, **{"21.2": ["pronto", "Coperchio chiuso"], "21.1": ["pronto", "Frutta integra"]})
        scala.aggiorna(e)
        primo = letti()
        scala.aggiorna(e)
        self.assertEqual(primo, letti())
        self.assertEqual(len(scala.controlla(self.t)["ultimo"]), 2)
        with self.assertRaises(ValueError):
            scala.aggiorna(dict(e, esiti={}))

    def test_alternativa_e_riscontro_passo_precedente(self):
        scala.scheda("21", seconda())
        scala.aggiorna(evento(self.t, **{"21.1": ["superato", "Cassetta trovata pronta in dispensa"],
                                        "21.2": ["pronto", "Coperchio provato"],
                                        "11": ["in corso", "Vetro colato nel recipiente"]}))
        d, md = scala.leggi()
        self.assertIn("Cassetta trovata", md)
        self.assertIn("Vetro colato", md)
        self.assertEqual(len(d["ultimo"]), 3)

    def test_senza_riscontro_o_dipendenza(self):
        scala.scheda("21", seconda())
        prima = letti()
        with self.assertRaisesRegex(ValueError, "prerequisiti"):
            scala.aggiorna(evento(self.t, **{"21.2": ["pronto", "Coperchio provato"]}))
        with self.assertRaisesRegex(ValueError, "concordano"):
            scala.aggiorna(dict(turno=self.t, esiti={"21.1": ["pronto", "Altra prova"]}))
        self.assertEqual(prima, letti())

    def test_salto_o_regressione(self):
        for t in ("2026-12-24_14", "2026-12-24_02"):
            with self.assertRaisesRegex(ValueError, "saltato"):
                scala.aggiorna(evento(t))

    def test_intera_giornata_senza_variazioni(self):
        t = self.t
        for _ in range(6):
            scala.aggiorna(evento(t))
            self.assertEqual(scala.controlla(t)["ultimo"], {})
            t = scala.dopo(t)
        self.assertEqual(t, "2026-12-25_10")

    def test_correzione_conserva_prove_e_id(self):
        scala.scheda("21", modello())
        scala.aggiorna(evento(self.t, **{"21.1": ["pronto", "Frutta integra"]}))
        scala.scheda("21", seconda())
        self.assertIn("Frutta integra", scala.leggi()[1])
        with self.assertRaisesRegex(ValueError, "Conservare"):
            scala.scheda("21", modello())

    def test_evento_senza_scheda(self):
        with self.assertRaisesRegex(ValueError, "manca la scheda"):
            scala.aggiorna(evento(self.t, **{"21.1": ["pronto", "Indicazione senza scheda"]}))

    def test_manca_verifica_o_versione_errata(self):
        for lettura in (None, {}, {scala.SCALA: letti()[scala.SCALA]}, letti()):
            if lettura and scala.DATI in lettura:
                lettura[scala.DATI]["sha"] = "0"*40
            with self.assertRaisesRegex(ValueError, "GitHub"):
                scala.rilettura("2026-12-24_06", lettura)

    def test_chiusura_rifiuta_ritardi_e_conferma_le_quattro_chiavi(self):
        scala.aggiorna(evento(self.t))
        for f, testo in (("stato.md", "**Ultimo turno verificato** · " + self.t),
                         ("attese.md", "**Aggiornate al turno " + self.t + "**"),
                         ("allineamenti/aron.jsonl", json.dumps({"turno": self.t}))):
            (scala.RADICE / f).write_text(testo)
        scala.chiusura(self.t)
        (scala.RADICE / "attese.md").write_text("**Aggiornate al turno 2026-12-24_06**")
        with self.assertRaisesRegex(ValueError, "attese"):
            scala.chiusura(self.t)

    def test_prova_fallita_non_sblocca_i_passi(self):
        scala.scheda("21", seconda())
        scala.aggiorna(evento(self.t, **{"21.1": ["bloccato", "La cassetta si è aperta in viaggio"]}))
        t = scala.dopo(self.t)
        with self.assertRaisesRegex(ValueError, "prerequisiti"):
            scala.aggiorna(evento(t, **{"21.2": ["pronto", "Prova priva della base"]}))
        self.assertIn("La cassetta si è aperta", scala.leggi()[1])

    def test_file_disallineati(self):
        scala.scheda("21", modello())
        f = scala.RADICE / scala.SCALA
        f.write_text(f.read_text().replace("21.1", "21.4"))
        with self.assertRaisesRegex(ValueError, "discordanti"):
            scala.leggi()


class Piano(TestCase):
    def setUp(self):
        self.sim = test_strategie.Strategie()
        self.sim.setUp()
        self.addCleanup(self.sim.doCleanups)
        self.voce = self.sim.s["Iris"]
        self.voce.update(attivita=["avvio", "tecnologia"], progetti={"21.1": "dried fruit"}, prova="fill as many baskets")
        self.sim.testi["Iris"] = "At the pantry fill as many baskets as you can with dried fruit in the fruit crate."

    def test_blocco_senza_scheda_e_via_libera_dopo_salvataggio(self):
        with self.assertRaisesRegex(ValueError, "scheda o passo"):
            self.sim.piano()
        scala.scheda("21", modello())
        p = self.sim.piano()
        self.assertEqual(p["versione"], 4)
        self.assertEqual(p["scala"][scala.SCALA], letti()[scala.SCALA]["sha"])

    def test_avvio_senza_riferimento_o_numero_di_comodo(self):
        for progetti in ({}, {"11": "dried fruit"}):
            self.voce["progetti"] = progetti
            with self.assertRaisesRegex(ValueError, "nuovo progetto"):
                self.sim.piano()

    def test_manca_classificazione(self):
        del self.voce["progetti"]
        with self.assertRaisesRegex(ValueError, "classificare"):
            self.sim.piano()

    def test_attivita_non_dichiarata(self):
        self.voce.update(attivita=["produzione"], progetti={})
        self.sim.testi["Iris"] = "Build a new fruit crate at the bench. Fill as many baskets as you can with dried fruit."
        with self.assertRaisesRegex(ValueError, "manca il passo"):
            self.sim.piano()

    def test_riferimento_falso(self):
        scala.scheda("21", modello())
        self.voce["progetti"] = {"21.1": "other object"}
        with self.assertRaisesRegex(ValueError, "citare"):
            self.sim.piano()

    def test_prerequisito_ed_esito_confermato(self):
        scala.scheda("21", seconda())
        self.voce["progetti"] = {"21.2": "dried fruit"}
        with self.assertRaisesRegex(ValueError, "prerequisito"):
            self.sim.piano()
        self.sim.turno = "2026-12-24_10"
        scala.aggiorna(evento(self.sim.turno, **{"21.1": ["pronto", "Frutta arrivata integra"]}))
        self.sim.piano()
        self.voce["progetti"] = {"21.1": "dried fruit"}
        with self.assertRaisesRegex(ValueError, "chiuso"):
            self.sim.piano()

    def test_ripresa_blocca_modifica_delle_schede(self):
        scala.scheda("21", modello())
        p = self.sim.piano()
        scala.scheda("21", seconda())
        from datetime import datetime
        with self.assertRaisesRegex(ValueError, "cambiate"):
            giro.prossima(p, "Iris", ["", ""], self.sim.turno,
                          ora=datetime(2026, 12, 24, 6, 35, tzinfo=giro.DUBLINO))

    def test_anche_riserva_midnight(self):
        prepara_scala(self, "2026-12-24_22")
        self.sim.turno = "2026-12-24_22"
        from mandato import assegna, raccogli
        self.sim.mandato = assegna(raccogli([], []), dict(self.sim.decisioni, P=["Vera", 2, "baskets"]))
        pre, mattina = deepcopy(self.sim.b), deepcopy(self.sim.b)
        for nome in giro.ORDINE:
            k = mattina if nome == "Nyx" else pre
            k["testi"][nome] = "Fold your blanket. Then sleep until " + ("noon." if nome == "Nyx" else "dawn.")
            k["strategie"][nome] = dict(progetti={}, attivita=["riposo"], scelta="Fase della razza", riscontro="Riposo")
        with self.assertRaisesRegex(ValueError, "scheda o passo"):
            self.sim.piano([pre, mattina])
