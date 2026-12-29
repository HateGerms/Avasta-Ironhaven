"""Prove della pagina «Atlas oggi»: i dati che il giro mantiene e i turni di notte."""
import json
from pathlib import Path
import re
import shutil
import tempfile
import unittest

import pagina as P

VERA = Path(P.__file__).resolve().parents[1]  # il repo vero, anche se una prova ha lasciato P.RADICE su una copia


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
        self.vera, self.finta = VERA, Path(tempfile.mkdtemp())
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

    def test_anche_un_caso_che_non_e_una_macchina_porta_il_suo_messaggio(self):
        f = self.finta / "allineamenti" / "segnalazioni.md"
        f.write_text("| Caso | Dove | Fatto, con date e turni | Stato | Messaggio |\n|---|---|---|---|---|\n"
                     "| Zaino | Gear | Numeri diversi | aperto, testo dato a Davide | Hi Ratiba, one thing.<br>**Email:** [account email] |\n"
                     "| Carro | Promenade | Pietre non segnate | inviato il 29 dicembre | Hi Ratiba, another thing. |\n"
                     "| Lente | Gear | Sparita | Chiuso il 30 dicembre | Hi Ratiba, a third thing. |\n"
                     "| Corda | Gear | Doppia | aperto, da verificare | |\n", encoding="utf-8")
        self.assertEqual([(c["nome"], c["tipo"]) for c in P.ratiba()], [("Zaino", "da mandare"), ("Carro", "mandato"), ("Lente", "risolto"), ("Corda", "aperto")])
        self.assertEqual(P.foglio(P.dati())["ratiba"]["messaggi"], ["Hi Ratiba, one thing.\n**Email:** [account email]"])
        for stato, atteso in (("inviato il 28 dicembre", True), ("Inviato da Davide", True), ("MANDATA ieri", True), ("testo dato a Davide; inviato da Davide il 28", True),
                              ("non inviato", False), ("Non ancora mandato", False), ("testo dato a Davide, che lo invia lui", False), ("aperto, da mandare", False)):
            self.assertEqual(P.partito(stato), atteso, stato)

    def test_stato_e_segnalazioni_dicono_la_stessa_cosa_sui_messaggi_per_ratiba(self):
        d = P.dati()
        d["aspettano"] = (["Messaggio a Ratiba: un caso d'inventario. Testo pronto in [segnalazioni](allineamenti/segnalazioni.md)."], [])
        d["ratiba"] = [dict(nome="Zaino", tipo="da mandare", chiave="", testo="Hi Ratiba, one thing.")]
        self.assertEqual(P.incoerenze(d), [])
        d["ratiba"][0]["tipo"] = "mandato"                      # Davide l'ha mandato, ma la voce è rimasta nello stato
        self.assertEqual(len(P.incoerenze(d)), 1)
        d["aspettano"] = (["Messaggio a Ratiba: la mandi lo stesso anche senza la data?"], [])   # una domanda, non un testo pronto
        self.assertEqual(P.incoerenze(d), [])
        self.assertEqual(P.incoerenze(P.dati()), [])            # i file di oggi sono coerenti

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

    def test_un_attesa_in_calendario_si_riassume_dalla_fase_in_cui_scade(self):
        d = self.fino_a("2026-12-28_14", "2026-12-28_14")
        d["attese"] = [dict(titolo="Fibra", chi="Kacia", origine="Davide", turno="2026-12-29_18",
                            testo="Midnight del 28: i fasci sono a bagno. Evening del 29: si guarda se la fibra si stacca; se sì, al filatoio.")]
        fibra = P.foglio(d)["attese"][0]
        self.assertEqual((fibra["prossimo"], fibra["corto"]), (False, "Si guarda se la fibra si stacca"))

    def test_la_chiusura_guarda_anche_i_diari_dei_programmi(self):
        self.assertEqual(P.diari(), [])
        diario = self.finta / "allineamenti" / "aron.jsonl"
        righe = diario.read_text(encoding="utf-8").splitlines()
        diario.write_text("\n".join(righe[:-1]) + "\n", encoding="utf-8")  # manca l'evento dell'ultimo turno
        guai = P.diari()
        self.assertEqual(len(guai), 1)
        self.assertTrue(guai[0].startswith("manutenzione: "), guai[0])

    def test_cio_che_aspetta_davide_sta_nelle_attese(self):
        f = self.finta / "attese.md"
        testo = f.read_text(encoding="utf-8")
        tolte = re.sub(r"(?ms)^## In attesa di Davide\n.*?(?=^## )", "## In attesa di Davide\n\n- Una decisione sola: sì o no?\n- Messaggio a Ratiba: una domanda.\n\n", testo)
        self.assertNotEqual(tolte, testo)
        f.write_text(tolte, encoding="utf-8")
        self.assertEqual(P.aspettano(), (["Messaggio a Ratiba: una domanda."], ["Una decisione sola: sì o no?"]))
        (self.finta / "stato.md").write_text("## In attesa di Davide\n\n- Scritta a mano nello stato: non conta.\n", encoding="utf-8")
        self.assertEqual(P.foglio(P.dati())["tocca"][0], "Una decisione sola: sì o no?")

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
        """In ogni fase: dopo un turno qualunque c'è una casella, dopo la Midnight due, dopo il Pre-dawn resta la seconda."""
        for nome, turno, piano, attese in (("dopo l'Afternoon", "2026-12-28_14", "2026-12-28_14", ["Nyx casella 1"]),
                                           ("dopo la Midnight", "2026-12-27_22", "2026-12-27_22", ["Nyx casella 1", "Nyx casella 2"]),
                                           ("dopo il Pre-dawn", "2026-12-28_02", "2026-12-27_22", ["Nyx casella 2"])):
            with self.subTest(fase=nome):
                self.setUp()
                d = self.fino_a(turno, piano)
                self.assertEqual(P.controlla(P.foglio(d), d["piano"]), [])
                d["piano"]["riletti"]["Nyx"] = []
                guasti = P.controlla(P.foglio(d), d["piano"])
                self.assertEqual(guasti, [f"ordini non ancora riletti dal server · {x}: da rileggere dal sito" for x in attese])
                self.tearDown()
        self.setUp()

    def test_oggi_la_pagina_passa_i_suoi_controlli_in_qualunque_fase(self):
        d = P.dati()
        self.assertEqual(P.controlla(P.foglio(d), d["piano"]), [])
        tolta = P.spunte.ORDINE[1]
        d["piano"]["riletti"][tolta] = []
        guasti = P.controlla(P.foglio(d), d["piano"])
        self.assertEqual(len(guasti), len(d["prossimi"]))            # una casella per ogni turno che deve ancora girare
        self.assertTrue(all(g.startswith(f"ordini non ancora riletti dal server · {tolta} casella") for g in guasti), guasti)

    # --- dopo il terzo controllo di ChatGPT, 28 dicembre 2026 ---

    def test_un_piano_che_non_copre_il_turno_che_arriva_ferma_la_pagina(self):
        d = self.fino_a("2026-12-28_14", "2026-12-28_10")           # registro dell'Afternoon, ma l'ultimo piano è quello di prima
        guasti = P.controlla(P.foglio(d), d["piano"])
        self.assertTrue(any("non copre il turno che arriva" in g for g in guasti), guasti)
        self.assertTrue(any(g.startswith("manca l'ordine per 2026-12-28_18") for g in guasti), guasti)

    def test_cio_che_la_rilettura_ha_lasciato_aperto_ferma_la_pagina(self):
        d = self.fino_a("2026-12-28_14", "2026-12-28_14")
        d["piano"]["aperti"] = ["Gromm: sul sito c'è una casella in più, che questo piano non prevede"]
        self.assertEqual(P.controlla(P.foglio(d), d["piano"]), ["ordini non ancora riletti dal server · Gromm: sul sito c'è una casella in più, che questo piano non prevede"])

    def test_un_ordine_corretto_non_va_in_pagina_con_la_riga_di_prima(self):
        d = self.fino_a("2026-12-28_14", "2026-12-28_14")
        p = d["piano"]
        prima = p["in_breve"]["Iris"][0]
        P.spunte.correggi(p, "Iris", 1, "Rifle the second barrel.", "Davide", "2026-12-28T15:00Z")
        self.assertEqual(P.foglio(d)["persone"][2]["ordini"][0]["it"], "")          # la riga di prima non si mostra più
        guasti = P.controlla(P.foglio(d), p)
        self.assertEqual(guasti, ["ordini non ancora riletti dal server · Iris casella 1: da rileggere dal sito",
                                  "righe in italiano degli ordini · Iris casella 1: manca la riga in italiano"])
        P.spunte.metti_brevi(p, {"Iris": ["Iris riga la seconda canna."]})
        P.spunte.segna(p, "Iris", 1, "Rifle the second barrel.")
        self.assertEqual(P.controlla(P.foglio(d), p), [])
        self.assertNotEqual(P.foglio(d)["persone"][2]["ordini"][0]["it"], prima)
        p["testi"]["Iris"][0] = "Changed by hand, the line still talks about the barrel."
        guasti = P.controlla(P.foglio(d), p)
        self.assertIn("righe in italiano degli ordini · Iris casella 1: la riga in italiano parla del testo di prima", guasti)

    def test_nessun_indirizzo_email_va_nei_dati(self):
        d = P.dati()
        d["ratiba"] = [dict(nome="Maglio", tipo="da mandare", chiave="", testo="Hi Ratiba.<br>**Email:** qualcuno@example.org<br>**World:** Atlas")]
        guasti = P.controlla(P.foglio(d))
        self.assertEqual(len(guasti), 1)
        self.assertIn("indirizzo email", guasti[0])
        d["ratiba"][0]["testo"] = f"Hi Ratiba.<br>**Email:** {P.SEGNAPOSTO}<br>**World:** Atlas"
        f = P.foglio(d)
        self.assertEqual(P.controlla(f), [])
        self.assertIn(P.SEGNAPOSTO, f["ratiba"]["messaggi"][0])
        js = (P.PAGINA / "pagina.js").read_text(encoding="utf-8")
        self.assertIn(f"const SEGNAPOSTO = '{P.SEGNAPOSTO}'", js)                   # la pagina lo sostituisce dal telefono
        self.assertIn("localStorage.setItem('atlas-email'", js)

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

    def test_senza_rete_basta_averla_aperta_una_volta(self):
        sw = (P.PAGINA / "sw.js").read_text(encoding="utf-8")
        pezzi = re.search(r"const PEZZI = \[(.*?)\];", sw).group(1)
        nomi = re.findall(r"'([^']+)'", pezzi)
        for dentro in ("./", "index.html", "pagina.css", "pagina.js", "dati.json", "manifest.webmanifest"):
            self.assertIn(dentro, nomi)                                          # messi da parte già all'installazione
        for nome in nomi:
            self.assertTrue(nome == "./" or (P.PAGINA / nome).is_file(), nome)
        h = (P.PAGINA / "index.html").read_text(encoding="utf-8")
        for citato in re.findall(r'(?:href|src)="([^"#:]+)"', h):
            self.assertIn(citato, nomi, f"index.html usa {citato}, che sw.js non mette da parte")
        self.assertIn("e.waitUntil(caches.open(DA_PARTE)", sw)
        self.assertIn("k.startsWith('atlas-oggi-') && k !== DA_PARTE", sw)       # le raccolte di prima si buttano, solo le sue
        self.assertIn("await buoni(r)", sw)                                      # un resoconto monco non sostituisce quello buono
        js = (P.PAGINA / "pagina.js").read_text(encoding="utf-8")
        for pezzo in ("localStorage.setItem('atlas-dati'", "function ridisegna(nuovi)", "foglio.dataset.chiave", "riempi(nel)", "if (ridisegna(nuovi)) serba(nuovi)", "function mostra(dati)"):
            self.assertIn(pezzo, js)
        self.assertNotIn("|| document.querySelector('.sotto')) return", js)      # un dettaglio aperto non ferma più l'aggiornamento
        radice = (P.PAGINA.parent / "sw.js").read_text(encoding="utf-8")         # il collegamento corto, che rimanda a docs/
        self.assertIn("register('../sw.js')", js)
        self.assertIn("c.add(new Request('./'", radice)
        self.assertNotIn("'atlas-oggi-", radice)                                 # una raccolta sua, che l'altro non butta
        self.assertIn('url=docs/', (P.PAGINA.parent / "index.html").read_text(encoding="utf-8"))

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


class UnFattoUnPosto(unittest.TestCase):
    """operativa/dove.md: le pagine scritte a mano hanno una forma che un programma può controllare, e lo stato lo
    scrive il programma."""

    TESTA = "| Cosa | Chi e dove | Da dove nasce | Quando, e che cosa si guarda |\n|---|---|---|---|\n"

    def setUp(self):
        self.vera, self.finta = VERA, Path(tempfile.mkdtemp())
        for c in ("allineamenti", "registri", "operativa"):
            (self.finta / c).mkdir()
        (self.finta / "registri" / "2026-12-29_02.md").write_text("# Pre-dawn del 29\n", encoding="utf-8")
        (self.finta / "allineamenti" / "decisioni.md").write_text("# Decisioni\n\n## Fibra d'ibisco: vicino casa\n\n## 7. Lega alluminio-litio\n\n## Doppio\n\n## Doppio\n", encoding="utf-8")
        self.progetti("2026-12-29_02")
        self.righe = ["| **Forno** | Lollino | Vera | [scade 2026-12-29_06] Morning del 29: scarica i mattoni. Al giro delle 06:35: quanti |",
                      "| **Drone** | Vera | Davide | [ogni Pre-dawn] Una visita al giorno, secondo il [piano](allineamenti/decisioni.md#7-lega-alluminio-litio) |",
                      "| **Ospiti** | Zone D | — | [se compaiono in una cronaca] Riserbo |"]
        P.RADICE = self.finta

    def tearDown(self):
        P.RADICE = self.vera
        shutil.rmtree(self.finta)

    def progetti(self, turno):
        (self.finta / "allineamenti" / "progetti.md").write_text(f"**Ultimo aggiornamento** · un turno (`{turno}`).\n", encoding="utf-8")

    def guai(self, righe=None, turno="2026-12-29_02", aggiornate="2026-12-29_02", testa=None):
        (self.finta / "attese.md").write_text(f"**Aggiornate al turno {aggiornate}**\n\n## In attesa di Davide\n\nNiente.\n\n## Attese\n\n"
                                              + (testa or self.TESTA) + "\n".join(self.righe if righe is None else righe) + "\n", encoding="utf-8")
        return P.coerenza(turno)

    def test_le_attese_in_forma_passano(self):
        self.assertEqual(self.guai(), [])

    def test_un_attesa_scaduta_ferma_la_chiusura(self):
        self.progetti("2026-12-29_06")
        guai = self.guai(turno="2026-12-29_06", aggiornate="2026-12-29_06")
        self.assertEqual(len(guai), 1)
        self.assertIn("«Forno»: scadeva al Morning del 29 (2026-12-29_06), che è già girato", guai[0])

    def test_attese_e_progetti_vanno_aggiornati_al_turno(self):
        guai = self.guai(turno="2026-12-29_06", righe=self.righe[1:])
        self.assertEqual([g.split(":")[0] for g in guai], ["attese.md", "allineamenti/progetti.md"])
        self.assertIn("l'ultimo registro è di 2026-12-29_06", guai[0])

    def test_una_riga_fuori_forma_non_passa(self):
        casi = (("| **Vasca** | Terrazza | Davide | Quando capita si guarda |", "comincia con [scade"),
                ("| **Lega** | Tutti | Davide | [scade 2026-12-30_06] " + "Storia di che cosa è successo. " * 30 + "|", "caratteri, al massimo 600"),
                ("| " + "**Titolo** " + "che racconta tutto " * 20 + "| A | B | [ogni giro] Si guarda |", "caratteri, al massimo 300"),
                ("| Senza grassetto | A | B | [ogni giro] Si guarda |", "comincia col titolo in **grassetto**"),
                ("| **Tre celle** | A | [ogni giro] Si guarda |", "servono quattro celle"),
                ("| **Forno** | Altro | Altro | [ogni giro] Di nuovo |", "c'è due volte"),
                ("| **Rimando** | A | B | [ogni giro] Vedi il [piano](allineamenti/manca.md) |", "allineamenti/manca.md, che non c'è"),
                ("| **Titolo sparito** | A | B | [ogni giro] Vedi la [decisione](allineamenti/decisioni.md#non-piu) |", "quel titolo non c'è più"))
        for riga, atteso in casi:
            guai = self.guai(self.righe + [riga])
            self.assertEqual(len(guai), 1, riga)
            self.assertIn(atteso, guai[0])
        vecchia = "| Cosa | Chi | Ultima volta | Prossima |\n|---|---|---|---|\n"
        self.assertIn("Le attese hanno una forma sola", self.guai(testa=vecchia)[0])
        spezzata = self.guai(self.righe[:1] + [""] + self.righe[1:])  # una riga vuota in mezzo: le due dopo restano fuori
        self.assertEqual((len(spezzata), all("fuori da una tabella" in g for g in spezzata)), (2, True))
        self.assertEqual(len(self.guai(self.righe[:2] + [""] + self.righe[2:])), 1)  # anche se dopo il vuoto ne resta una sola

    def test_senza_la_sezione_di_davide_la_chiusura_si_ferma(self):
        self.guai()
        f = self.finta / "attese.md"
        f.write_text(f.read_text(encoding="utf-8").replace("## In attesa di Davide", "## Decisioni che aspettano"), encoding="utf-8")
        guai = P.coerenza("2026-12-29_02")
        self.assertEqual(len(guai), 1)
        self.assertIn("manca la sezione «## In attesa di Davide»", guai[0])

    def test_un_pezzo_senza_segno_ferma_la_chiusura(self):
        f = self.finta / "allineamenti" / "progetti.md"
        f.write_text(f.read_text(encoding="utf-8") + "\n## 1. Fonte\n\n| Pezzo | Chi | Serve | Stato |\n|---|---|---|---|\n"
                     "| Pompa | Baldrik | — | ✅ Provata |\n| **Radiatore** | Baldrik | Rame | Imbullonato, manca l'acqua |\n", encoding="utf-8")
        guai = self.guai()
        self.assertEqual(len(guai), 1)
        self.assertIn("«Fonte», pezzo «Radiatore»: lo Stato comincia col suo segno", guai[0])

    def test_un_rimando_morto_si_vede_in_qualunque_pagina_viva(self):
        (self.finta / "operativa" / "nota.md").write_text("Vedi la [decisione](../allineamenti/decisioni.md#non-piu) e il [piano](../allineamenti/decisioni.md#doppio).\n", encoding="utf-8")
        (self.finta / "storico").mkdir()
        (self.finta / "storico" / "vecchia.md").write_text("Un [rimando](sparito.md) di una volta.\n", encoding="utf-8")
        (self.finta / "registri" / "2026-12-28_22.md").write_text("Un [rimando](sparito.md) in un registro passato.\n", encoding="utf-8")
        guai = self.guai()
        self.assertEqual(len(guai), 1)
        self.assertIn("operativa/nota.md: il rimando «decisione»", guai[0])
        (self.finta / "registri" / "2026-12-29_02.md").write_text("# Pre-dawn\n\nLa [lettura](../letture/2026-12-29_02.json).\n", encoding="utf-8")
        self.assertEqual(len(self.guai()), 2)  # l'ultimo registro si guarda: la lettura a cui rimanda deve esserci

    def test_cio_che_scrive_un_programma_e_i_rimandi_non_contano_nella_lunghezza(self):
        lunga = "| **Aron** · <!--aron-->" + "macchina " * 80 + "<!--/aron--> | Aron | B | [ogni giro] Proposta in cima al [registro lungo lungo](allineamenti/decisioni.md#doppio-1) |"
        self.assertEqual(self.guai(self.righe + [lunga]), [])

    def test_i_titoli_come_li_chiama_github(self):
        self.assertEqual(P.ancore((self.finta / "allineamenti" / "decisioni.md").read_text(encoding="utf-8")),
                         {"decisioni", "fibra-dibisco-vicino-casa", "7-lega-alluminio-litio", "doppio", "doppio-1"})
        buoni = "| **Rimandi** | A | B | [ogni giro] [riga](allineamenti/decisioni.md#L12), [rete](https://example.org/x#y), [titolo](allineamenti/decisioni.md#fibra-dibisco-vicino-casa) |"
        self.assertEqual(self.guai(self.righe + [buoni]), [])

    def test_le_pagine_di_oggi_stanno_in_piedi(self):
        P.RADICE = self.vera
        self.assertEqual(P.coerenza(P.dati()["turno"]), [])

    def test_stato_md_e_quello_che_scrive_il_programma(self):
        P.RADICE = self.vera
        d = P.dati()
        scritto = (self.vera / "stato.md").read_text(encoding="utf-8")
        self.assertEqual(scritto, P.stato_md(d, P.foglio(d)), "lo stato non si scrive a mano: rifarlo con python3 strumenti/pagina.py")
        self.assertIn(f"**Ultimo turno verificato** · {d['turno']} ·", scritto)
        for n in P.ORDINE:
            self.assertIn(f"| {n} | ", scritto)


class SuGit(unittest.TestCase):
    def test_nessun_indirizzo_email_nei_file_pubblici(self):
        """Il repo è pubblico: un indirizzo non deve tornarci, in nessun file. Nei messaggi va il segnaposto."""
        radice, trovati = Path(P.__file__).resolve().parents[1], []
        for f in radice.rglob("*"):
            if f.name == "unica.html":  # la prova in un file solo: resta sul computer di chi la fa, git non la prende
                continue
            if f.is_file() and ".git" not in f.parts and "__pycache__" not in f.parts and f.suffix not in (".png", ".jpg", ".ico", ".pyc"):
                try:
                    testo = f.read_text(encoding="utf-8")
                except UnicodeDecodeError:
                    continue
                if f.name == "test_pagina.py":
                    testo = testo.replace("qualcuno@example.org", "")
                trovati += [f"{f.relative_to(radice)}: {x}" for x in P.EMAIL.findall(testo)]
        self.assertEqual(trovati, [])

    def test_dati_json_e_quello_dei_file_del_giro(self):
        scritto = json.loads((P.PAGINA / "dati.json").read_text(encoding="utf-8"))
        self.assertEqual(scritto, json.loads(json.dumps(P.foglio(P.dati()))), "rifare con: python3 strumenti/pagina.py")


if __name__ == "__main__":
    unittest.main()
