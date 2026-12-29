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
        self.assertGreater(len(f["scorte"]["voci"]), 20)                       # le scorte arrivano sulla pagina, coi numeri
        self.assertTrue(all(x["voce"] and x["quanto"] for x in f["scorte"]["voci"]))
        self.assertGreater(len(f["scorte"]["rese"]), 20)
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

    def test_un_passo_prende_la_frase_del_suo_turno_anche_in_grassetto_o_senza_due_punti(self):
        prossimo = "2026-12-29_02"
        passo = lambda segno, testo: P.passo(dict(nome="Pezzo", segno=segno, testo=testo), prossimo)
        casi = (("adesso", "Finito all'Afternoon del 28, manometro dalla Midnight. **Morning del 29: prima carica**, bauxite macinata e soda forte. Poi si filtra", ("2026-12-29_06", "Prima carica, bauxite macinata e soda forte")),
                ("manca", "Da fare. Piombo 🔄: la galena è alla baia; **Morning del 29** Fabbro la fonde nei crogioli e cola lingotti. Fluorite: sacchi", ("2026-12-29_06", "Fabbro la fonde nei crogioli e cola lingotti")),
                ("adesso", "**Morning del 29**: Iris taglia gli anodi", ("2026-12-29_06", "Iris taglia gli anodi")),
                ("adesso", "Banco pronto. Al Morning del 29 Julia monta il primo lotto; poi si conta", ("2026-12-29_06", "Al Morning del 29 Julia monta il primo lotto")),
                ("fatto", "**Midnight del 28**: seconda canna rigata dalla culatta alla volata", ("2026-12-28_22", "Seconda canna rigata dalla culatta alla volata")),
                ("fatto", "Due celle in funzione. Al Pre-dawn del 29 Gromm porta i vasi accanto al recipiente", ("", "Due celle in funzione")))  # un passo fatto non porta la data di un turno che deve ancora girare
        for segno, testo, atteso in casi:
            x = passo(segno, testo)
            self.assertEqual((x["turno"], x["corto"]), atteso, testo)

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

    def test_un_turno_che_non_esiste_si_dice_senza_fermare_il_programma_a_meta(self):
        attese = self.finta / "attese.md"
        buone = attese.read_text(encoding="utf-8")
        (self.finta / "operativa").mkdir()
        shutil.copy(self.vera / "operativa" / "gestore.md", self.finta / "operativa" / "gestore.md")
        attese.write_text(re.sub(r"\[scade \d{4}-\d\d-\d\d_", "[scade 2026-13-29_", buone, count=1), encoding="utf-8")  # mese 13
        with self.assertRaises(SystemExit) as uscita:
            P.scrivi()
        self.assertIn("non toccati, i dati hanno un guasto", str(uscita.exception))
        self.assertIn("«[scade 2026-13-29_", str(uscita.exception))
        self.assertIn("non è un turno che esiste", str(uscita.exception))
        attese.write_text(buone, encoding="utf-8")
        for cartella, nome in (("letture", "2026-12-29_11.json"), ("registri", "2026-13-01_02.md")):                      # ora 11, mese 13
            storto = self.finta / cartella / nome
            storto.write_text("{}", encoding="utf-8")
            with self.assertRaises(SystemExit) as uscita:
                P.scrivi()
            self.assertIn(f"{cartella}/{nome}: «{nome.split('.')[0]}» non è un turno che esiste", str(uscita.exception))
            storto.unlink()
        segnalazioni = self.finta / "allineamenti" / "segnalazioni.md"                                                    # una colonna che il programma non conosce
        segnalazioni.write_text(segnalazioni.read_text(encoding="utf-8").replace("Chiusura e fonte", "Chiusura", 1), encoding="utf-8")
        with self.assertRaises(SystemExit) as uscita:
            P.scrivi()
        self.assertIn("non toccati: il programma si è fermato su qualcosa che non sa leggere (KeyError: 'Chiusura e fonte'; pagina.py, riga", str(uscita.exception))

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
        intero = lambda testo: re.search(r"(?s)\nconst UNDICI = (\[.*?\]);\nconst intero = d => \{.*?\n\};\n", testo)
        self.assertEqual(intero(sw).group(0), intero((P.PAGINA / "pagina.js").read_text(encoding="utf-8")).group(0))  # pagina e programma di servizio giudicano un resoconto allo stesso modo
        self.assertEqual(json.loads(intero(sw).group(1).replace("'", '"')), P.ORDINE)  # e gli undici sono quelli del programma che scrive i dati
        self.assertIn("return intero(await r.clone().json())", sw)
        self.assertIn("!t.arriva && t.id === d.turno.id", intero(sw).group(0))                                  # il turno dato per ultimo dev'essere fra i risolti…
        scritto = json.loads((P.PAGINA / "dati.json").read_text(encoding="utf-8"))
        self.assertIn(scritto["turno"]["id"], [t["id"] for t in scritto["turni"] if not t["arriva"]])             # …e nei dati veri c'è sempre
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
    SCORTE = ("# Scorte e rese\n\n## Scorte\n\n| Voce | Quanto | Fonte | Per cosa |\n|---|---|---|---|\n"
              "| Mattoni refrattari | 18 in cottura nel forno dei vasi | Nymeris, Midnight del 28 | Cella dell'alluminio |\n"
              "| Soda caustica forte | 6 vasi pieni al laboratorio | Vera a Kacia, Pre-dawn del 29 | Allumina |\n"
              "| Canne da 14,50 mm | 2 da 95 cm, rigate | Iris a Durin, Evening e Midnight del 28 | Da decidere con [Davide](decisioni.md#doppio) |\n"
              "| Linea telefonica isolata | 65 metri nuovi | Aeryth | Telefono |\n"
              "| Polvere nera | Tutta a Gundren | — | — |\n"
              "| Motori elettrici | 12 finiti | Julia | Macchine |\n"
              "| Pezzi della fonte | Tutti montati | Baldrik | Prova |\n\n"
              "**Carenze dette da Kacia al Pre-dawn del 29 dicembre** · bende pulite, tela.\n\n"
              "## Rese per turno\n\n| Lavoro | Resa | Fonte |\n|---|---|---|\n| Mattoni refrattari, Lollino | 18 per turno | Noon del 28 |\n"
              "| Soda caustica forte, Vera | da 5 a 6 vasi | Midnight del 28 |\n\n**Midnight del 28** · Soda forte: 6 vasi.\n")

    def setUp(self):
        self.vera, self.finta = VERA, Path(tempfile.mkdtemp())
        for c in ("allineamenti", "registri", "operativa"):
            (self.finta / c).mkdir()
        (self.finta / "registri" / "2026-12-29_02.md").write_text("# Pre-dawn del 29\n", encoding="utf-8")
        (self.finta / "allineamenti" / "decisioni.md").write_text("# Decisioni\n\n## Fibra d'ibisco: vicino casa\n\n## 7. Lega alluminio-litio\n\n## Doppio\n\n## Doppio\n", encoding="utf-8")
        self.progetti("2026-12-29_02")
        (self.finta / "allineamenti" / "scorte.md").write_text(self.SCORTE, encoding="utf-8")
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

    def pezzi(self, *righe, fuori=""):
        """Scrive in progetti.md un progetto con quei pezzi (nome, serve, stato) e rende i guai della chiusura."""
        f = self.finta / "allineamenti" / "progetti.md"
        f.write_text("**Ultimo aggiornamento** · un turno (`2026-12-29_02`).\n\n" + fuori + "\n\n## 7. Lega alluminio-litio\n\n| Pezzo | Chi | Serve | Stato |\n|---|---|---|---|\n"
                     + "".join(f"| {nome} | Vera | {serve} | {stato} |\n" for nome, serve, stato in righe), encoding="utf-8")
        return self.guai()

    def test_le_scorte_si_leggono_con_carenze_e_rese(self):
        s = P.scorte("2026-12-29_02")
        self.assertEqual([x["voce"] for x in s["voci"] if x["nuova"]], ["Soda caustica forte"])    # la fonte nomina il turno
        self.assertEqual([x["voce"] for x in P.scorte("2026-12-28_22")["voci"] if x["nuova"]], ["Mattoni refrattari", "Canne da 14,50 mm"])
        self.assertEqual(len(s["voci"]), 7)
        self.assertEqual(s["voci"][2], dict(voce="Canne da 14,50 mm", quanto="2 da 95 cm, rigate", fonte="Iris a Durin, Evening e Midnight del 28 dicembre", per="Da decidere con Davide", nuova=False))  # il mese lo aggiunge il programma
        self.assertEqual((s["voci"][4]["fonte"], s["voci"][4]["per"]), ("", ""))                    # un trattino è una cella vuota
        self.assertEqual(s["carenze"], dict(titolo="Carenze dette da Kacia al Pre-dawn del 29 dicembre", testo="bende pulite, tela."))
        self.assertEqual(s["rese"], [dict(lavoro="Mattoni refrattari, Lollino", resa="18 per turno", fonte="Noon del 28 dicembre"),
                                     dict(lavoro="Soda caustica forte, Vera", resa="da 5 a 6 vasi", fonte="Midnight del 28 dicembre")])

    def test_una_quantita_di_scorta_nei_progetti_ferma_la_chiusura(self):
        casi = ((("Cella della soda", "Vaso poroso", "✅ Due celle in funzione; **6 vasi di soda forte** al laboratorio alla Midnight del 28"), ["«6 vasi di soda» è una quantità di scorta, e sta solo in allineamenti/scorte.md, alla voce «Soda caustica forte»"]),
                (("Mattoni refrattari", "Caolino", "🔄 Midnight del 28: i 18 mattoni cuociono nel forno dei vasi"), ["pezzo «Mattoni refrattari»: «18 mattoni»"]),
                (("Mattoni refrattari", "Caolino", "🔄 Lollino: 18 al Noon; 20 cotti all'Afternoon, e altri due."), ["«18 al Noon»", "«20 cotti all'Afternoon»", "«due»"]),
                (("Canne forate", "Perforatrice", "✅ Evening del 28: due canne da 95 cm forate a 14,50 mm"), ["«due canne»"]),
                (("Imbocco dei tunnel", "Linea", "✅ Morning del 28: 19 metri di linea stesi, suona"), ["«19 metri di linea»"]),
                (("Polvere nera", "—", "⏹️ Varrik ha dato a Gundren 13 contenitori di polvere (circa 19 libbre in grani)"), ["«13 contenitori di polvere»", "«19 libbre»"]),
                (("Recipiente di piombo", "Piombo", "⬜ Da fare. Acido ✅: 2 giare e mezza. Piombo 🔄: 1 carico alla baia"), ["«2 giare»", "«1 carico»"]),
                (("Cella della soda", "Vaso poroso", "✅ Vera da sola con due celle: da 5 a 6 vasi in un turno"), ["«6 vasi»"]),
                (("Mattoni refrattari", "Caolino", "🔄 Scorte salite a 18 mattoni"), ["«18 mattoni»"]))
        for riga, attesi in casi:
            guai = self.pezzi(riga)
            self.assertEqual(len(guai), len(attesi), (riga, guai))
            for guaio, atteso in zip(guai, attesi):
                self.assertIn(atteso, guaio)
                self.assertIn("Qui si toglie il numero e resta lo stato del pezzo; quanto ne serve va nella colonna «Serve»", guaio)
        fuori = self.pezzi(fuori="**Obiettivo** · 300 colpi completi. Al 28 dicembre: 18 mattoni cotti.\n\n## In pausa e in coda\n\n- **Motori** · dodici finiti; il dodicesimo è sul mulino a sfere.")
        self.assertEqual([g.split(": «")[1].split("»")[0] for g in fuori], ["18 mattoni", "dodici finiti"])
        self.assertIn("allineamenti/progetti.md, in cima: «18 mattoni»", fuori[0])
        self.assertIn("«In pausa e in coda», voce «Motori»", fuori[1])
        self.assertEqual(self.pezzi(fuori="## In pausa e in coda\n\n- **Motori** · il motore 11 è libero, poi il motore 12."), [])  # il nome di una cosa, non quante sono
        storta = self.pezzi(fuori="## In pausa e in coda\n\n- **Posta pneumatica** · in pausa.\n- Mech suit: manca l'equilibrio.")  # una voce scritta in un altro modo non arriverebbe sulla pagina
        self.assertEqual(len(storta), 1)
        self.assertIn("«In pausa e in coda»: la riga «- Mech suit: manca l'equilibrio.…» non si legge. Ogni voce è «- **Titolo** · testo»", storta[0])
        tante = self.pezzi(*[("Cella della soda", "—", f"✅ {n} vasi di soda forte") for n in range(2, 13)])
        self.assertEqual((len(tante), tante[-1]), (9, "allineamenti/progetti.md: altre 3 quantità di scorta, da togliere allo stesso modo"))

    def test_misure_date_e_bisogni_non_sono_quantita_di_scorta(self):
        buone = (("Tracciato", "—", "✅ Misurato: 2860 passi fino alle vecchie coltivazioni, pendenze da 2 a 4 gradi. Servono 1334 rotaie da tre metri per le due file, 1340 con curve e giunti"),
                 ("Motore a vuoto", "Undicesimo motore di Julia", "🔄 **Morning del 29**: il motore 11 come carico al posto delle lampade, due avvii e due arresti"),
                 ("Radiatore", "Tubi di rame", "✅ Afternoon del 28: 3,5 litri d'acqua, aria spurgata; 📜 \"calibrated up to 60 amperes\" e 📜 \"Two 95-cm barrels stand rifled\""),
                 ("Mattoni refrattari", "40 mattoni cotti", "🔄 Morning del 29: se il forno è freddo Lollino li scarica e li conta. Servono almeno 40 mattoni cotti per la cella (Davide, 28 dicembre 13:19)"),
                 ("Canne forate", "Perforatrice", "✅ Evening del 28: le canne da 95 cm sono forate a 14,50 mm; seconda canna rigata il 28 dicembre 2026, vedi `2026-12-28_22`"),
                 ("Bossoli da 14,50 mm", "Coppette d'ottone", "✅ Fatti e contati validi il 20 dicembre"),
                 ("Imbocco dei tunnel", "19 metri di linea: Varrik ne ha 65 nuovi", "✅ Morning del 28: linea stesa, sesto apparecchio montato"),
                 ("Cella della soda", "Vaso poroso", "✅ Due celle in funzione. Al Pre-dawn del 29 Gromm porta i vasi di soda forte al recipiente ([decisione](decisioni.md#7-lega-alluminio-litio))"),
                 ("Sei apparecchi con gancio", "—", "✅ Fatti; coperchio sui dodici bulloni, una carica ogni due giorni fino al 29 dicembre circa"),
                 ("Polvere nera", "—", "⏹️ **Produzione chiusa** (Davide, 28 dicembre 13:19). Evening del 28 ✅: tutta a Gundren, vedi il passo 1 della scala"),
                 ("Gatling", "—", "✅ A otto canne, montata sul carro da 2000 libbre; l'ultimo sacco da 25 libbre è finito, la Gatling a otto canne spara"),
                 ("Recipiente a pressione", "Bauxite", "🔄 I due recipienti sono in pressione; il telaio ha due barre di rinforzo e quattro contenitori vuoti accanto"),
                 ("Mattoni refrattari", "Caolino", "🔄 Lollino e Arzazi lavorano in due. Il forno ha una capacità di 40 mattoni, è un forno per 40 mattoni"))
        self.assertEqual(self.pezzi(*buone, fuori="Tre o quattro progetti aperti insieme. La storia dei passi da 1 a 25 resta nella scala.\n\n> **In pausa** (27 dicembre, 18:35): il minerale si porta col Brak."), [])
        # la prima parola di una voce che non dice che cos'è («Pezzi della fonte») non fa di «due pezzi» una scorta
        self.assertEqual(self.pezzi(("Coperchio", "—", "✅ In due pezzi, chiuso con 12 bulloni")), [])

    def test_la_tabella_delle_scorte_si_legge_per_intero(self):
        f = self.finta / "allineamenti" / "scorte.md"
        casi = ((("| Polvere nera | Tutta a Gundren | — | — |", "| Polvere nera | Tutta a Gundren | 13 | contenitori | — | — |"), "riga 11: questa riga di tabella non viene letta, ha 6 celle e la sua tabella ne ha 4", 1),
                (("| Motori elettrici | 12 finiti | Julia | Macchine |", "| Motori elettrici | 12 finiti | Julia | Macchine |\n| Motori elettrici | 13 | Julia | Macchine |"), "«Motori elettrici»: c'è due volte", 1),
                (("| Motori elettrici | 12 finiti | Julia | Macchine |", "| Motori elettrici | — | Julia | Macchine |"), "«Motori elettrici»: «Quanto» è vuoto", 1),
                (("| Voce | Quanto | Fonte | Per cosa |", "| Voce | Quanto | Per cosa |"), "la tabella di «Scorte» non si legge, e sulla pagina sparirebbe", 8),
                (("| Voce | Quanto | Fonte | Per cosa |\n|---|---|---|---|\n", "| Voce | Quanto | Fonte | Per cosa |\n"), "riga 6: questa riga di tabella non viene letta, non ha sopra un'intestazione", 9),  # senza la riga di trattini
                (("| Polvere nera |", "\n\n| Polvere nera |"), "riga 13: questa riga di tabella non viene letta", 3),                                   # due righe vuote la spezzano
                (("## Rese per turno\n\n| Lavoro | Resa | Fonte |\n|---|---|---|\n| Mattoni refrattari, Lollino | 18 per turno | Noon del 28 |\n| Soda caustica forte, Vera | da 5 a 6 vasi | Midnight del 28 |\n", "## Rese per turno\n"), "la tabella di «Rese per turno» non si legge", 1),
                (("| Mattoni refrattari, Lollino | 18 per turno | Noon del 28 |", "| Mattoni refrattari, Lollino | 18 per turno |"), "questa riga di tabella non viene letta, ha 2 celle e la sua tabella ne ha 3", 1))
        for (vecchio, nuovo), atteso, quanti in casi:
            self.assertEqual(self.SCORTE.count(vecchio), 1, vecchio)
            f.write_text(self.SCORTE.replace(vecchio, nuovo), encoding="utf-8")
            guai = self.guai()
            self.assertEqual(len(guai), quanti, (nuovo, guai))
            self.assertTrue(any(atteso in g for g in guai), (atteso, guai))
        for buona in (self.SCORTE.replace("| Polvere nera |", "\n| Polvere nera |"),       # una riga vuota non spezza la tabella
                      self.SCORTE.replace("| Polvere nera |", "  | Polvere nera |")):       # una riga rientrata si legge come le altre
            f.write_text(buona, encoding="utf-8")
            self.assertEqual((self.guai(), len(P.scorte("2026-12-29_02")["voci"])), ([], 7))

    def test_le_carenze_dopo_un_predawn_sono_quelle_della_notte(self):
        f = self.finta / "allineamenti" / "scorte.md"
        for titolo, passa in (("Pre-dawn del 28 dicembre", False), ("Pre-dawn del 29", False), ("Pre-dawn del 29 novembre", False),  # la notte prima, senza mese, un altro mese
                              ("Pre-dawn del 29 dicembre 2026", True), ("Pre-dawn del 29 dicembre", True)):
            f.write_text(self.SCORTE.replace("Pre-dawn del 29 dicembre", titolo), encoding="utf-8")
            guai = self.guai()
            self.assertEqual(len(guai), 0 if passa else 1, (titolo, guai))
            if not passa:
                self.assertIn(f"le carenze sono «Carenze dette da Kacia al {titolo}», ma il rapporto di Kacia è arrivato adesso", guai[0])
                self.assertIn("«**Carenze dette da Kacia al Pre-dawn del 29 dicembre** · …»", guai[0])
        self.progetti("2026-12-29_06")
        (self.finta / "registri" / "2026-12-29_06.md").write_text("# Morning del 29\n", encoding="utf-8")
        self.assertEqual(self.guai(righe=self.righe[1:], turno="2026-12-29_06", aggiornate="2026-12-29_06"), [])  # fuori dal Pre-dawn non si chiede

    def test_il_mese_delle_fonti_lo_scrive_il_programma(self):
        testo = self.SCORTE.replace("| Linea telefonica isolata | 65 metri nuovi | Aeryth | Telefono |", "| Linea telefonica isolata | 65 metri nuovi, al Pre-dawn del 29 se ne stendono altri | Aeryth, Evening e Midnight del 31 | Telefono |")
        dopo = P.fonti_col_mese(testo, "2027-01-02_06")
        cambiate = [(a, b) for a, b in zip(testo.split("\n"), dopo.split("\n")) if a != b]
        self.assertEqual([b for _, b in cambiate], [
            "| Mattoni refrattari | 18 in cottura nel forno dei vasi | Nymeris, Midnight del 28 dicembre | Cella dell'alluminio |",
            "| Soda caustica forte | 6 vasi pieni al laboratorio | Vera a Kacia, Pre-dawn del 29 dicembre | Allumina |",
            "| Canne da 14,50 mm | 2 da 95 cm, rigate | Iris a Durin, Evening e Midnight del 28 dicembre | Da decidere con [Davide](decisioni.md#doppio) |",
            "| Linea telefonica isolata | 65 metri nuovi, al Pre-dawn del 29 se ne stendono altri | Aeryth, Evening e Midnight del 31 dicembre | Telefono |",  # solo la fonte, e il mese di prima
            "| Mattoni refrattari, Lollino | 18 per turno | Noon del 28 dicembre |",
            "| Soda caustica forte, Vera | da 5 a 6 vasi | Midnight del 28 dicembre |"])
        self.assertEqual(P.fonti_col_mese(dopo, "2027-01-02_06"), dopo)                                  # una fonte col mese resta com'è
        self.assertIn("Vera a Kacia, Pre-dawn del 2 gennaio", P.fonti_col_mese(testo.replace("Pre-dawn del 29 |", "Pre-dawn del 2 |"), "2027-01-02_06"))
        self.assertEqual(P.mese_del_turno("Midnight", 28, "2027-03-01_02"), "febbraio")
        self.assertEqual(P.mese_del_turno("Pre-dawn", 1, "2027-01-01_02"), "gennaio")                     # il turno appena girato
        self.assertEqual(P.mese_del_turno("Midnight", 31, "2027-01-01_02"), "dicembre")                   # e quello di ieri, a cavallo dell'anno
        self.assertIsNone(P.mese_del_turno("Morning", 30, "2026-12-29_02"))                              # un turno che deve ancora venire: non il 30 novembre
        self.assertIsNone(P.mese_del_turno("Midnight", 31, "2027-03-01_02"))                             # febbraio non ha il 31, e il 31 gennaio è troppo indietro
        self.assertIn("| Vera a Kacia, Morning del 30 |", P.fonti_col_mese(testo.replace("Pre-dawn del 29 |", "Morning del 30 |"), "2026-12-29_02"))  # resta com'è
        # una voce ferma da un mese esatto non passa per aggiornata: la sua fonte ha il mese di allora
        f = self.finta / "allineamenti" / "scorte.md"
        f.write_text(P.fonti_col_mese(self.SCORTE, "2026-12-29_02"), encoding="utf-8")
        self.assertEqual([x["voce"] for x in P.scorte("2027-01-28_22")["voci"] if x["nuova"]], [])
        self.assertEqual([x["voce"] for x in P.scorte("2026-12-28_22")["voci"] if x["nuova"]], ["Mattoni refrattari", "Canne da 14,50 mm"])

    def test_il_primo_del_mese_col_suo_segno(self):
        riga = "## Scorte\n\n| Voce | Quanto | Fonte | Per cosa |\n|---|---|---|---|\n| Prova | 3 vasi | {} | Prova |\n"
        fonte = lambda testo: P.celle(testo.split("\n")[4])[2]
        for scritta, attesa in (("Vera, Pre-dawn del 1°", "Vera, Pre-dawn del 1° gennaio"), ("Vera, Pre-dawn del 1º", "Vera, Pre-dawn del 1º gennaio"),
                                ("Vera, Pre-dawn dell'1", "Vera, Pre-dawn dell'1 gennaio"), ("Vera, Pre-dawn del 1", "Vera, Pre-dawn del 1 gennaio"),
                                ("Vera, Pre-dawn del 1° dicembre", "Vera, Pre-dawn del 1° dicembre"),      # ha già il suo mese: non si tocca
                                ("Vera, Pre-dawn del 1° gennaio", "Vera, Pre-dawn del 1° gennaio")):
            una = P.fonti_col_mese(riga.format(scritta), "2027-01-01_02")
            self.assertEqual(fonte(una), attesa)
            self.assertEqual(P.fonti_col_mese(una, "2027-01-01_02"), una)                                # rifatto, non cambia più niente
        (self.finta / "allineamenti" / "scorte.md").write_text(self.SCORTE.replace("Nymeris, Midnight del 28", "Nymeris, Pre-dawn del 1°").replace("Vera a Kacia, Pre-dawn del 29", "Vera a Kacia, Pre-dawn del 1° dicembre"), encoding="utf-8")
        s = P.scorte("2027-01-01_02")
        self.assertEqual([(x["voce"], x["fonte"]) for x in s["voci"] if x["nuova"]], [("Mattoni refrattari", "Nymeris, Pre-dawn del 1° gennaio")])  # quella del primo dicembre non è di oggi
        self.assertEqual(s["voci"][1]["fonte"], "Vera a Kacia, Pre-dawn del 1° dicembre")

    def test_la_fonte_di_una_scorta_puo_dire_il_mese(self):
        f = self.finta / "allineamenti" / "scorte.md"
        for fonte, nuova in (("Nymeris, Midnight del 28", True), ("Nymeris, Midnight del 28 dicembre", True), ("Nymeris, Midnight del 28 novembre", False), ("Nymeris, Midnight del 2", False)):
            f.write_text(self.SCORTE.replace("Nymeris, Midnight del 28", fonte), encoding="utf-8")
            self.assertEqual(P.scorte("2026-12-28_22")["voci"][0]["nuova"], nuova, fonte)

    def test_una_riga_di_tabella_che_non_si_legge_ferma_la_chiusura(self):
        pezzi = "\n## 7. Lega\n\n| Pezzo | Chi | Serve | Stato |\n|---|---|---|---|\n| Pompa | Baldrik | — | ✅ Provata |\n| Mattoni | Lollino con Arzazi | Caolino | 🔄 In cottura |\n| Filtro | Nymeris | Tela | ⬜ Da fare |\n"
        f = self.finta / "allineamenti" / "progetti.md"
        base = f.read_text(encoding="utf-8")
        f.write_text(base + pezzi, encoding="utf-8")
        self.assertEqual(self.guai(), [])
        f.write_text(base + pezzi.replace("Lollino con Arzazi", "Lollino | Arzazi"), encoding="utf-8")  # una barra dritta dentro una cella
        guai = self.guai()
        self.assertEqual(len(guai), 1)
        self.assertIn("allineamenti/progetti.md, riga 8: questa riga di tabella non viene letta, ha 5 celle e la sua tabella ne ha 4 (Pezzo | Chi | Serve | Stato)", guai[0])
        f.write_text(base + pezzi.replace("| Mattoni |", " | Mattoni |"), encoding="utf-8")              # uno spazio davanti: si legge lo stesso, e i pezzi restano tre
        self.assertEqual(self.guai(), [])
        self.assertEqual([len(t) for t in P.tabelle(P.leggi("allineamenti/progetti.md"))], [3])
        (self.finta / "registri" / "2026-12-29_02.md").write_text("# Pre-dawn del 29\n\n| Chi | Ordine | Che cosa è successo | Numeri | Segno |\n|---|---|---|---|---|\n"
                                                                   "| Vera | Lavoro | Fatto | — | ✅ |\n| Nyx | Lavoro | Fatto | — | ✅ | in più |\n", encoding="utf-8")
        self.assertIn("registri/2026-12-29_02.md, riga 6: questa riga di tabella non viene letta, ha 6 celle e la sua tabella ne ha 5", self.guai()[0])

    def test_un_attesa_rientrata_si_legge_e_una_data_che_non_esiste_no(self):
        self.progetti("2026-12-29_06")
        (self.finta / "registri" / "2026-12-29_06.md").write_text("# Morning del 29\n", encoding="utf-8")
        rientrata = self.guai(righe=[" " + self.righe[0]] + self.righe[1:], turno="2026-12-29_06", aggiornate="2026-12-29_06")
        self.assertEqual(len(rientrata), 1)                                   # la riga rientrata non sparisce: la sua scadenza si vede
        self.assertIn("«Forno»: scadeva al Morning del 29", rientrata[0])
        for data in ("2026-12-33_06", "2027-02-31_06"):
            guai = self.guai(righe=[self.righe[0].replace("2026-12-29_06", data)] + self.righe[1:], turno="2026-12-29_06", aggiornate="2026-12-29_06")
            self.assertEqual(len(guai), 1, guai)
            self.assertIn(f"«Forno»: «[scade {data}]» non è un turno che esiste", guai[0])

    def test_una_voce_per_davide_senza_trattino_non_sparisce_in_silenzio(self):
        f = self.finta / "attese.md"
        def con(sezione):
            self.guai()
            f.write_text(f.read_text(encoding="utf-8").replace("## In attesa di Davide\n\nNiente.\n", "## In attesa di Davide\n\n" + sezione), encoding="utf-8")
            return P.coerenza("2026-12-29_02")
        self.assertEqual(con("- La fonte: rete o cella?\n- Le canne: che cosa farne.\n"), [])
        senza = con("- La fonte: rete o cella?\nLe canne: che cosa farne.\n")
        self.assertEqual(len(senza), 1)
        self.assertIn("la riga «Le canne: che cosa farne.…» non comincia col trattino, e così non arriva a «Tocca a te»", senza[0])
        self.assertIn("è vuota. Se non c'è niente si scrive «Niente.»", con("")[0])
        self.assertIn("c'è «Niente.» insieme a delle voci", con("Niente.\n- La fonte: rete o cella?\n")[0])

    def test_una_voce_per_davide_rientrata_e_una_voce(self):
        f = self.finta / "attese.md"
        self.guai()
        f.write_text(f.read_text(encoding="utf-8").replace("## In attesa di Davide\n\nNiente.\n", "## In attesa di Davide\n\n - La fonte: rete o cella?\n   - Le canne: che cosa farne.\n"), encoding="utf-8")
        self.assertEqual(P.coerenza("2026-12-29_02"), [])
        self.assertEqual(P.aspettano()[1], ["La fonte: rete o cella?", "Le canne: che cosa farne."])  # chi controlla e chi scrive la pagina leggono le stesse righe

    def test_un_intestazione_ripetuta_a_meta_non_fa_perdere_le_righe_dopo(self):
        f = self.finta / "allineamenti" / "scorte.md"
        f.write_text(self.SCORTE.replace("| Polvere nera |", "| Voce | Quanto | Fonte | Per cosa |\n|---|---|---|---|\n| Polvere nera |"), encoding="utf-8")
        self.assertEqual((self.guai(), len(P.scorte("2026-12-29_02")["voci"])), ([], 7))
        f = self.finta / "allineamenti" / "progetti.md"
        testa = "| Pezzo | Chi | Serve | Stato |\n|---|---|---|---|\n"
        f.write_text(f.read_text(encoding="utf-8") + "\n## 7. Lega\n\n**Obiettivo** · Lastre.\n\n" + testa + "| Pompa | Baldrik | — | ✅ Provata |\n" + testa + "| Filtro | Nymeris | Tela | ⬜ Da fare |\n", encoding="utf-8")
        self.assertEqual(self.guai(), [])
        self.assertEqual([x["nome"] for x in P.progetti()[0][0]["pezzi"]], ["Pompa", "Filtro"])

    def test_una_colonna_con_un_altro_nome_ferma_la_chiusura(self):
        f = self.finta / "allineamenti" / "progetti.md"
        base = f.read_text(encoding="utf-8")
        f.write_text(base + "\n## 7. Lega\n\n| Pezzo | Chi | Serve | Stato attuale |\n|---|---|---|---|\n| Pompa | Baldrik | — | ✅ Provata |\n", encoding="utf-8")
        guai = self.guai()
        self.assertEqual(len(guai), 1)
        self.assertIn("«Lega»: la tabella ha le colonne «Pezzo | Chi | Serve | Stato attuale», e la pagina legge «Pezzo | Chi | Serve | Stato»", guai[0])
        f.write_text(base + "\n## 7 Lega\n\n| Pezzo | Chi | Serve | Stato |\n|---|---|---|---|\n| Pompa | Baldrik | — | ✅ Provata |\n", encoding="utf-8")  # il titolo senza il punto
        guai = self.guai()
        self.assertEqual(len(guai), 1)
        self.assertIn("il titolo «## 7 Lega» non si legge. Un progetto è «## N. Nome»", guai[0])
        f.write_text(base, encoding="utf-8")
        registro = self.finta / "registri" / "2026-12-29_02.md"
        righe = "".join(f"| {n} | Lavoro | Fatto | — | ✅ |\n" for n in P.ORDINE)
        registro.write_text("# Pre-dawn del 29\n\n| Chi | Ordine | Che cosa è successo | Numeri | Segno |\n|---|---|---|---|---|\n" + righe, encoding="utf-8")
        self.assertEqual(self.guai(), [])
        registro.write_text("# Pre-dawn del 29\n\n| Chi | Ordine | Esito | Numeri | Segno |\n|---|---|---|---|---|\n" + righe, encoding="utf-8")
        guai = self.guai()
        self.assertEqual(len(guai), 1)
        self.assertIn("registri/2026-12-29_02.md, riga 3: nella tabella degli esiti manca «Che cosa è successo» (le colonne sono «Chi | Ordine | Esito | Numeri | Segno»)", guai[0])

    def test_un_personaggio_con_due_righe_negli_esiti_ferma_la_chiusura(self):
        registro = self.finta / "registri" / "2026-12-29_02.md"
        righe = "".join(f"| {n} | Lavoro | Fatto | — | ✅ |\n" for n in P.ORDINE)
        registro.write_text("# Pre-dawn del 29\n\n| Chi | Ordine | Che cosa è successo | Numeri | Segno |\n|---|---|---|---|---|\n" + righe + "| Vera | test | test | 9 | ❌ |\n", encoding="utf-8")
        guai = self.guai()
        self.assertEqual(len(guai), 1)
        self.assertIn("«Vera» ha 2 righe negli esiti, e sulla pagina ne arriverebbe una sola", guai[0])

    def test_una_riga_senza_la_barra_davanti_non_sparisce_in_silenzio(self):
        f = self.finta / "allineamenti" / "scorte.md"
        f.write_text(self.SCORTE.replace("| Pezzi della fonte | Tutti montati | Baldrik | Prova |", "Pezzi della fonte | Tutti montati | Baldrik | Prova |"), encoding="utf-8")  # l'ultima della tabella
        guai = self.guai()
        self.assertEqual(len(guai), 1)
        self.assertIn("allineamenti/scorte.md, riga 13: questa riga di tabella non viene letta, le manca la barra dritta all'inizio", guai[0])
        f.write_text(self.SCORTE, encoding="utf-8")
        self.progetti("2026-12-29_06")
        (self.finta / "registri" / "2026-12-29_06.md").write_text("# Morning del 29\n", encoding="utf-8")
        guai = self.guai(righe=self.righe[1:] + [self.righe[0][2:]], turno="2026-12-29_06", aggiornate="2026-12-29_06")  # un'attesa scaduta, senza la barra davanti
        self.assertEqual(len(guai), 1)
        self.assertIn("attese.md, riga 13: a questa riga manca la barra dritta all'inizio", guai[0])

    def test_il_mese_scritto_dopo_il_giorno_conta(self):
        testo = "Pre-dawn del 29 gennaio: un richiamo dentro un lavoro vero"
        self.assertEqual(P.dove_nomina("Pre-dawn del 29", testo, "dicembre"), -1)   # non è il Pre-dawn del 29 dicembre
        self.assertEqual(P.dove_nomina("Pre-dawn del 29", testo, "gennaio"), 0)
        self.assertEqual(P.dove_nomina("Pre-dawn del 29", "Pre-dawn del 29: un richiamo", "dicembre"), 0)  # senza mese vale come prima
        passo = lambda testo: P.passo(dict(nome="Pezzo", segno="adesso", testo=testo), "2026-12-29_02")
        self.assertEqual(passo("Morning del 29 gennaio: prima carica")["turno"], "2027-01-29_06")
        self.assertEqual(passo("Morning del 29 dicembre: prima carica")["turno"], "2026-12-29_06")
        self.assertEqual(passo("Morning del 29: prima carica")["turno"], "2026-12-29_06")
        self.assertEqual(passo("Morning del 31 febbraio: una data che non c'è")["turno"], "")

    def test_il_giorno_1_non_e_il_giorno_10(self):
        testo = "Pre-dawn del 10: Kacia conta. Pre-dawn del 1: Vera visita il drone"
        self.assertEqual(P.dove_nomina("Pre-dawn del 1", testo), testo.index("Pre-dawn del 1:"))
        self.assertEqual(P.dove_nomina("Pre-dawn del 2", "Pre-dawn del 29: niente"), -1)
        x = P.passo(dict(nome="Pezzo", segno="adesso", testo="Morning del 10: prima cosa. Morning del 1: seconda cosa"), "2027-01-01_02")
        self.assertEqual((x["turno"], x["corto"]), ("2027-01-01_06", "Seconda cosa"))

    def test_una_lettura_piu_nuova_del_registro_ferma_la_chiusura(self):
        (self.finta / "letture").mkdir()
        (self.finta / "letture" / "2026-12-29_02.json").write_text("{}", encoding="utf-8")
        self.assertEqual(self.guai(), [])                                     # lettura e registro dello stesso turno: a posto
        (self.finta / "letture" / "2026-12-29_06.json").write_text("{}", encoding="utf-8")
        guai = self.guai()
        self.assertEqual(len(guai), 1)
        self.assertIn("letture/2026-12-29_06.json c'è già, ma il registro di quel turno no: il giro dopo il Morning del 29 è rimasto a metà", guai[0])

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
        parte = scritto[scritto.index("## Scorte"):scritto.index("## Macchine")]  # le scorte: dove stanno e quali sono cambiate, senza i numeri
        self.assertIn(f"{len(d['scorte']['voci'])} voci", parte)
        self.assertEqual(P.quantita(parte, P.nomi_scorte()), [])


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
