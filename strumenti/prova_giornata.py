"""Prova generale dei giri, in una copia del repo: non tocca il gioco, il repo vero né la pagina pubblicata.

    python3 strumenti/prova_giornata.py            # sei turni di fila, poi avanti fino a passare il cambio del mese
    python3 strumenti/prova_giornata.py --corta    # solo i sei turni

Copia il repo in una cartella temporanea e ci fa girare i turni uno dopo l'altro con i programmi veri, chiamati da
terminale come li chiama il giro: lettura leggera e `gear.py ricomponi`, `manutenzione.py --nomi` ed `--evento`,
`piano.py scadenze`, `nuovo`, `correggi`, `breve`, `segna`, `segna-tutti`, `manca`, e `pagina.py`. Il sito è finto:
due caselle a testa, che scorrono quando il turno gira. Nei primi sei turni mette alla prova i casi storti, ognuno
nella sua fase: giro interrotto e ripreso, casella non salvata, caselle scambiate, scheda senza turno, intestazioni
perse, lettura salvata senza registro, carenze della notte prima, quantità di scorta scritta nei progetti, ordine corretto con e senza riga breve, un testo della pagina rimasto in italiano, un turno nominato in un'altra forma, casella in più scritta a mano da Davide e poi adottata, server
che non rilegge un personaggio, `--dopo` sbagliato. Se nel diario di Aron ci sono macchine segnate assenti, al primo
turno le chiude come dopo una risposta dello sviluppatore, e guarda che valgano come nominate (Davide, 28 dicembre). Dopo ogni turno della giornata, e intorno al cambio del mese,
rifà tutte le prove, l'autotest di check.py e i controlli di manutenzione, componenti e pagina.

Che cosa non prova: il contenuto degli ordini. I suoi ordini sono finti e non passerebbero `check.check`, che vuole le
deleghe e il Gear veri: quello si guarda sugli ordini veri, a ogni giro. Qui si prova ciò che sta intorno.
"""
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

VERA = Path(__file__).resolve().parents[1]
COPIA = Path(tempfile.mkdtemp(prefix="giornata_")) / "repo"
shutil.copytree(VERA, COPIA, ignore=shutil.ignore_patterns(".git", "__pycache__", "unica.html", "*.tmp"))
sys.path.insert(0, str(COPIA / "strumenti"))
import gear   # noqa: E402  (quelli della copia)
import piano  # noqa: E402
import pagina  # noqa: E402
import manutenzione  # noqa: E402
from check import ORDINE  # noqa: E402

assert gear.RADICE == COPIA and piano.RADICE == COPIA, "la prova deve lavorare sulla copia"
FASI = gear.FASI
MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]
# Ciò che la pagina vera tiene in localStorage: il Gear visto al turno prima, già dal primo turno simulato.
MEMORIA_DEL_SITO = {n: {"a": None, "b": s["voci"]} for n, s in gear.carica(gear.ultima()).items() if n in ORDINE}
esiti, fatti = [], []


def giro(*argomenti):
    """Un programma della copia, da terminale. Rende (codice d'uscita, ciò che ha scritto)."""
    r = subprocess.run([sys.executable, *map(str, argomenti)], cwd=COPIA, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def dico(nome, ok, nota=""):
    esiti.append(bool(ok))
    fatti.append(nome)
    if not ok:
        print(f"    NO  {nome}" + (f" · {str(nota)[:300]}" if nota != "" else ""))


def piu(turno, ore=4):
    return (datetime.strptime(turno, "%Y-%m-%d_%H") + timedelta(hours=ore)).strftime("%Y-%m-%d_%H")


def file_json(nome, dati):
    f = COPIA.parent / nome
    f.write_text(dati if isinstance(dati, str) else json.dumps(dati, ensure_ascii=False), encoding="utf-8")
    return f


def ultimo(cartella, estensione):
    return sorted(f.stem for f in (COPIA / cartella).glob("*." + estensione) if gear.TURNO.fullmatch(f.stem))[-1]


def carica_piano(turno):
    return json.loads((COPIA / "piani" / f"{turno}.json").read_text(encoding="utf-8"))


# --- il sito finto: due caselle a testa ---

risolto = ultimo("registri", "md")
in_vigore = carica_piano(ultimo("piani", "json"))
caselle = {n: ([t for t, d in zip(in_vigore["testi"][n], in_vigore["destinazioni"]) if d > risolto] + [None, None])[:2] for n in ORDINE}
assert all(caselle[n][0] for n in ORDINE), f"l'ultimo piano non copre il turno dopo {risolto}: prima va chiuso il giro vero"
a_mano = set()  # testi che Davide ha scritto da sé sul sito


def dal_server(nomi=ORDINE, vecchio=False):
    """Ciò che dà window.__serverImpronte(): le impronte delle due caselle di ognuno."""
    imp = lambda t: None if t is None else gear.impronta_testo(t)[:2 if vecchio else 3]
    return {n: [imp(caselle[n][0]), imp(caselle[n][1])] for n in nomi}


def scrivi(n, casella, testo):
    """window.__scrivi e __scrivi2: solo in una casella vuota."""
    assert caselle[n][casella - 1] is None, f"{n} casella {casella} già piena"
    caselle[n][casella - 1] = testo


def testo_ordine(n, turno):
    if turno.endswith("_02"):
        return f"You, {n}, finish one small useful thing before {turno[5:10]}, then go to your own sleeping place and sleep until dawn."
    return f"You, {n}, do the {FASI[turno[-2:]]} work planned for {turno[:10]} at your bench, all shift. Then tell Kacia Binva aloud what is finished."


def riga_breve(n, turno):
    return f"{n}: the work planned for the {piano.nome_turno(turno)}."


# --- un giro ---

def leggi_schede(turno, girati, piena):
    """Passi 2 e 3: la lettura leggera, ricomposta e salvata; le macchine nominate."""
    base_turno = gear.ultima()
    base = gear.carica(base_turno)
    etichetta = gear.etichetta(turno)
    vera = {}
    for n in ORDINE:
        s = dict(base[n])
        s.update(turno=etichetta, inCalcolo=False, prima=caselle[n][0], seconda=caselle[n][1],
                 intestazione=f"{etichetta}\n\n{s['nome']} has entered {FASI[turno[-2:]].lower()} phase with the instructions {girati[n]}\n\n31m ago",
                 scene=[f"Listen First Start You, {s['nome']}, worked through the {FASI[turno[-2:]]} shift as planned.\n\nCreate image\n31m ago"])
        vera[n] = {k: s.get(k) for k in gear.ORDINE_CAMPI}
    macchina = None
    if piena and turno.endswith("_10"):  # una voce nuova nel Gear e una macchina nominata nella cronaca
        vera["Iris"]["voci"] = vera["Iris"]["voci"] + ["one proof gauge made in the test shift"]
        righe = [(k, r["modello"]) for k, r in manutenzione.nomi(COPIA).items()]
        macchina = next(r for r in righe if re.fullmatch(r"[a-z |]+", r[1]))  # un nome scritto per esteso, non un'espressione
        vera["Iris"]["scene"] = [f"Iris works at the {macchina[1].strip().split('|')[0]} all shift.\n\nCreate image\n31m ago"]
    rc, stampate = giro("strumenti/gear.py", "impronte")
    leggera = json.loads(json.dumps(gear.compatta(vera, json.loads(stampate), MEMORIA_DEL_SITO)))
    if piena and turno.endswith("_10"):
        dico("di un Gear cambiato escono solo le righe cambiate", "voci" not in leggera["Iris"] and leggera["Iris"].get("righe", {}).get("via") == []
             and [t for _, t in leggera["Iris"]["righe"]["piu"]] == ["one proof gauge made in the test shift"], leggera["Iris"].get("righe"))
    if piena and turno.endswith("_22"):  # letture storte: non devono passare
        storta = json.loads(json.dumps(leggera)); storta["Nyx"]["turno"] = None
        rc, o = giro("strumenti/gear.py", "ricomponi", turno, file_json("storta.json", storta))
        dico("una scheda senza turno non si salva", rc != 0 and "Nyx" in o and "non «" in o, o)
        storta = json.loads(json.dumps(leggera))
        for n in ORDINE:
            storta[n]["i"] = None
        rc, o = giro("strumenti/gear.py", "ricomponi", turno, file_json("storta.json", storta))
        dico("una lettura che ha perso le intestazioni non si salva", rc != 0 and o.count("manca l'intestazione") == len(ORDINE), o)
        storta = json.loads(json.dumps(leggera)); storta["Durin"]["turno"] = gear.etichetta(piu(turno, -4))
        rc, o = giro("strumenti/gear.py", "ricomponi", turno, file_json("storta.json", storta))
        dico("una scheda ferma al turno prima non si salva", rc != 0 and "Durin" in o, o)
        dico("e niente è stato salvato", not (COPIA / "letture" / f"{turno}.json").exists())
    rc, o = giro("strumenti/gear.py", "ricomponi", turno, file_json("leggera.json", leggera))
    fuori_piano = [n for n in ORDINE for c in caselle[n] if c in a_mano]
    if fuori_piano:  # un testo scritto a mano da Davide non è in nessun piano: il programma chiede di copiarlo dalla pagina
        dico("un ordine scritto a mano non è in nessun piano, e il programma lo dice", rc != 0 and "non è in nessun piano" in o, o)
        for n in fuori_piano:
            for campo, c in (("prima", caselle[n][0]), ("seconda", caselle[n][1])):
                if c in a_mano:
                    leggera[n][campo] = c
        rc, o = giro("strumenti/gear.py", "ricomponi", turno, file_json("leggera.json", leggera))
        dico("col testo copiato dalla pagina la lettura passa, con l'avviso", rc == 0 and "copiata dalla pagina" in o, o)
    dico(f"lettura leggera ricomposta e salvata ({turno})", rc == 0 and gear.carica(turno) == vera, o)
    if piena:
        dico("la lettura leggera pesa meno di quella intera", len(json.dumps(leggera)) < 0.8 * len(json.dumps(vera)))
        scambiate = [x for x in o.splitlines() if "scritto per" in x]
        dico("nessun avviso sulle caselle quando sono al loro posto", not scambiate, scambiate)
    if macchina:
        dico("la voce nuova del Gear arriva", "one proof gauge" in o, o)
    rc, o = giro("strumenti/manutenzione.py", "--nomi", turno)
    citati = json.loads(re.search(r"citati: (\[.*\])", o).group(1)) if rc == 0 else []
    dico(f"macchine nominate lette ({turno})", rc == 0 and (not macchina or macchina[0] in citati), o)
    return citati


def macchine_del_diario():
    """Le macchine come le ricostruisce il diario di Aron: catalogo più eventi."""
    with (COPIA / "allineamenti" / "beni.csv").open(encoding="utf-8", newline="") as f:
        elenco = list(csv.DictReader(f))
    eventi = [json.loads(r) for r in (COPIA / "allineamenti" / "aron.jsonl").read_text(encoding="utf-8").splitlines() if r.strip()]
    return manutenzione.ricostruisci(elenco, eventi)


def registra(turno, citati, richieste, chiudi=False):
    """Passi 3 e 7: registro corto, diario di Aron, stato. `chiudi`: le assenze aperte si chiudono, come dopo una
    risposta dello sviluppatore."""
    fase, g, mese = FASI[turno[-2:]], int(turno[8:10]), MESI[int(turno[5:7]) - 1]
    righe = [f"# {fase} del {g} {mese} {turno[:4]}", "", f"Registro di prova del turno {turno}: giro simulato.", "",
             "| Chi | Ordine | Che cosa è successo | Numeri | Segno |", "|---|---|---|---|---|"]
    righe += [f"| {n} | {richieste.get(n) or 'Work of the turn'} | Rehearsal: the work was done as asked. | — | ✅ |" for n in ORDINE]
    evento = dict(turno=turno, citati=citati, stati={}, nuovi={}, nota=f"Giro di prova del turno {turno}")
    if turno.endswith("_22"):
        evento["rapporto"] = "ricevuto"
        righe += ["", f"Rapporto Aron [ricevuto] {evento['nota']}"]
    assenti = sorted(k for k, b in macchine_del_diario().items() if b["assenza"]) if chiudi else []
    if assenti:  # rimesse dallo sviluppatore: valgono come trovate e funzionanti, cioè chiuse e nominate nello stesso evento
        evento["chiarite"] = {k: "Prova, rimessa dallo sviluppatore" for k in assenti}
        evento["citati"] = sorted(set(citati) | set(assenti))
        evento["stati"] = {k: "Prova, rimessa dallo sviluppatore: vale come trovata e funzionante" for k in assenti}
        righe += [""] + [f"Chiusura assenza [{k}] Prova, rimessa dallo sviluppatore" for k in assenti]
    (COPIA / "registri" / f"{turno}.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    rc, o = giro("strumenti/manutenzione.py", "--evento", file_json("aron.json", evento))
    dico(f"evento del diario di Aron ({turno})", rc == 0, o)
    if assenti:
        dopo = macchine_del_diario()
        da_nominare = manutenzione.scadute(dopo, turno)
        dico("le macchine rimesse dallo sviluppatore non sono più assenti e valgono come nominate: Aron non ci deve andare",
             not any(b["assenza"] for b in dopo.values()) and not any(k in da_nominare for k in assenti)
             and all(manutenzione.viva(dopo[k], manutenzione.oggi(turno)) for k in assenti), [assenti, da_nominare[:6]])
    # attese e progetti aggiornati al turno; un'attesa scaduta prende la scadenza nuova. Lo stato lo scrive pagina.py
    def nuova_scadenza(m):
        x = m.group(1)
        while x <= turno:
            x = piu(x, 24)
        return f"[scade {x}]"
    for pagina_a_mano, modello in ((COPIA / "attese.md", r"(\*\*Aggiornate al turno )\d{4}-\d\d-\d\d_\d\d(\*\*)"),
                                   (COPIA / "allineamenti" / "progetti.md", r"(\*\*Ultimo aggiornamento\*\* · [^\n]*`)\d{4}-\d\d-\d\d_\d\d(`)")):
        testo, quante = re.subn(modello, r"\g<1>" + turno + r"\g<2>", pagina_a_mano.read_text(encoding="utf-8"))
        assert quante == 1, pagina_a_mano
        pagina_a_mano.write_text(re.sub(r"\[scade (\d{4}-\d\d-\d\d_\d\d)\]", nuova_scadenza, testo), encoding="utf-8")
    if turno.endswith("_02"):  # al Pre-dawn arriva il rapporto delle scorte: la riga delle carenze prende la notte nuova
        scorte = COPIA / "allineamenti" / "scorte.md"
        testo, quante = re.subn(r"(?m)^(\*\*Shortages, )[^*]*(\*\*)", r"\g<1>" + piano.nome_turno(turno) + r"\g<2>", scorte.read_text(encoding="utf-8"))
        assert quante == 1, scorte
        scorte.write_text(testo, encoding="utf-8")
    return assenti


def scrivi_ordini(turno, piena):
    """Passi 1, 5 e 6: scadenze, piano nuovo, scrittura sul sito, rilettura dal server."""
    fase = turno[-2:]
    dest = piano.destinazioni(turno)
    rc, o = giro("strumenti/piano.py", "scadenze", *dest)
    dico(f"scadenze del giro, divise per che cosa chiedono ({turno})", rc == 0 and (not o or o.startswith(("VERIFICARE", "ORDINARE", "SCADUTE"))), o[:200])
    f_piano = COPIA / "piani" / f"{turno}.json"
    testi = {n: [caselle[n][i] if caselle[n][i] in a_mano else testo_ordine(n, d) for i, d in enumerate(dest)] for n in ORDINE}
    brevi = {n: [riga_breve(n, d) for d in dest] for n in ORDINE}
    rc, o = giro("strumenti/piano.py", "nuovo", turno, file_json("testi.json", dict(testi=testi, in_breve=brevi)))
    dico(f"piano salvato prima di scrivere sul sito ({turno})", rc == 0 and f_piano.exists(), o)
    rilette = lambda *altro, **come: giro("strumenti/piano.py", "segna-tutti", f_piano, file_json("lette.json", dal_server(**come)), *altro)
    da_scrivere = [(n, i + 1, testi[n][i]) for n in ORDINE for i in range(len(dest)) if caselle[n][i] is None]
    if piena and fase == "22":  # il giro si interrompe a metà scrittura, e riprende
        for n, i, t in da_scrivere[:7]:
            scrivi(n, i, t)
        rc, o = giro("strumenti/piano.py", "nuovo", turno, COPIA.parent / "testi.json")
        dico("alla ripresa il piano salvato non si sovrascrive", rc != 0 and "esiste già" in o, o)
        rc, o = rilette()
        dico("alla ripresa la rilettura dice che cosa è già sul sito e che cosa manca", rc == 1 and o.count("sul sito è vuota") == len(da_scrivere) - 7, o)
        rc, o = giro("strumenti/piano.py", "manca", f_piano)
        dico("un giro interrotto non risulta chiuso", rc == 1 and "completo" not in o)
        rc, o = giro("strumenti/pagina.py")
        dico("e la pagina non si aggiorna", rc != 0 and "non toccati" in o, o)
        da_scrivere = da_scrivere[7:]
    for n, i, t in da_scrivere:
        scrivi(n, i, t)
    if piena and fase == "22":  # una casella non salvata dal sito, e due caselle scambiate
        persa, caselle["Varrik"][0] = caselle["Varrik"][0], None
        caselle["Nyx"] = caselle["Nyx"][::-1]
        rc, o = rilette()
        dico("una casella persa e due scambiate si vedono alla rilettura", rc == 1 and "Varrik casella 1: sul sito è vuota" in o and o.count("sul sito c'è un altro testo") == 2 and "Nyx casella 2: sul sito c'è un altro testo" in o, o)
        caselle["Varrik"][0], caselle["Nyx"] = persa, caselle["Nyx"][::-1]
    if piena and fase == "14":  # il server non riesce a rileggere un personaggio
        monca = dal_server(); monca["Aeryth"] = None
        rc, o = giro("strumenti/piano.py", "segna-tutti", f_piano, file_json("lette.json", monca))
        dico("un personaggio non riletto non è «casella vuota», e il piano resta aperto", rc == 1 and "Aeryth: il server non l'ha riletto" in o and "vuota" not in o, o)
        rc, o = giro("strumenti/piano.py", "manca", f_piano)
        dico("e il piano se lo ricorda", rc == 1 and "Aeryth: il server non l'ha riletto" in o, o)
    if piena and fase == "18":  # spunta di una casella sola, prima sbagliata e poi giusta; impronte del sito.js di prima
        rc, o = rilette(vecchio=True)
        dico("le impronte a due numeri del programma di prima valgono ancora", (rc, o) == (0, "completo"), o)
        rc, o = giro("strumenti/piano.py", "segna", f_piano, "Iris", 1, *gear.impronta_testo("Another text."))
        dico("una casella sola che non torna perde la spunta", rc == 1 and "Iris casella 1: da rileggere dal sito" in o and carica_piano(turno)["riletti"]["Iris"] == [], o)
    rc, o = rilette()
    dico(f"ordini riletti dal server: completo ({turno})", (rc, o) == (0, "completo"), o)
    if piena:
        for sbagliato in (piu(dest[-1], 0), piu(dest[-1], 24), "domani"):
            rc, o = giro("strumenti/piano.py", "manca", f_piano, "--dopo", sbagliato)
            dico(f"manca --dopo {sbagliato} non dice «completo»", rc != 0 and "completo" not in o, o)


def al_predawn(turno, piena):
    """Il giro del Pre-dawn: il Morning è già scritto, si corregge dove serve e si rilegge con --dopo."""
    f_piano = COPIA / "piani" / f"{piu(turno, -4)}.json"
    rilette = lambda *altro: giro("strumenti/piano.py", "segna-tutti", f_piano, file_json("lette.json", dal_server()), "--dopo", turno, *altro)
    if not piena:
        rc, o = rilette()
        dico(f"il Morning scritto alla Midnight è ancora al suo posto ({turno})", (rc, o) == (0, "completo"), o)
        return
    rc, o = giro("strumenti/piano.py", "scadenze", piu(turno))
    dico("scadenze del giro del Pre-dawn: il Morning già scritto non è «da ordinare»", rc == 0 and "ORDINARE in questo giro" not in o, o[:200])
    # prima di rileggere: la spunta della Midnight non basta più, e una casella già girata non si tocca
    rc, o = giro("strumenti/piano.py", "manca", f_piano, "--dopo", turno)
    dico("dopo il Pre-dawn il Morning va riletto: la spunta della Midnight non basta", rc == 1 and o.count("la spunta è di prima che girasse Pre-dawn") == len(ORDINE), o)
    rc, o = giro("strumenti/pagina.py")
    dico("e senza rilettura la pagina non si aggiorna", rc != 0 and "non ancora riletti dal server" in o, o)
    com_era = f_piano.read_bytes()
    rc, o = giro("strumenti/piano.py", "correggi", f_piano, "Nyx", 1, file_json("nuovo.txt", "You, Nyx, do something else."), "prova", "Nyx does something else.")
    dico("l'ordine di un turno già girato non si corregge, nemmeno senza --dopo, e il piano resta com'era", rc != 0 and "già girato" in o and f_piano.read_bytes() == com_era, o)
    rc, o = rilette()
    dico(f"il Morning scritto alla Midnight è ancora al suo posto ({turno})", (rc, o) == (0, "completo"), o)
    # un ordine corretto, con la sua riga breve
    nuovo = "You, Julia, run the two brine cells all morning instead. Then tell Kacia Binva aloud how many jars are full."
    rc, o = giro("strumenti/piano.py", "correggi", f_piano, "Julia", 2, file_json("nuovo.txt", nuovo), "Davide: prima le celle", "Julia runs the cells all morning.")
    dico("l'ordine corretto torna da rileggere", rc == 1 and o == "Julia casella 2: da rileggere dal sito", o)
    rc, o = giro("strumenti/pagina.py")
    dico("finché non è riletto la pagina non lo mostra", rc != 0 and "Julia casella 2" in o, o)
    rc, o = rilette()
    dico("sul sito c'è ancora il testo di prima, e si vede", rc == 1 and "Julia casella 2: sul sito c'è un altro testo" in o, o)
    caselle["Julia"][0] = nuovo  # window.__correggi
    # un ordine corretto senza riga breve: la pagina non mostra quella di prima
    p = carica_piano(piu(turno, -4))
    altro = "You, Iris, proof the third barrel with the plug gauge this morning. Then tell Durin aloud the count."
    piano.correggi(p, "Iris", 2, altro, "prova", "2026-12-29T02:41Z")
    for n in piano.RESIDENTI:  # se l'ordine vero di Iris portava la delega di un abitante, la prova aggiorna anche la sua riga
        righe, di = (p.get("in_breve") or {}).get(n) or [], (p.get("breve_di") or {}).get(n) or []
        frasi = piano.incarico(p, n, 2)
        if len(righe) > 1 and righe[1] and not piano.stessa(di[1], piano.impronta(frasi)):
            righe[1], di[1] = (righe[1], piano.impronta(frasi)) if frasi else ("", None)
    f_piano.write_text(json.dumps(p, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    caselle["Iris"][0] = altro
    rc, o = rilette()
    dico("ordine corretto senza riga breve: manca la riga", rc == 1 and o == "Iris casella 2: manca la riga breve", o)
    rc, o = giro("strumenti/pagina.py")
    dico("e la pagina non si aggiorna con la riga di prima", rc != 0 and "manca la riga breve" in o, o)
    rc, o = giro("strumenti/piano.py", "breve", f_piano, file_json("righe.json", {"Iris": [p["in_breve"]["Iris"][0], "Iris proofs the third barrel."]}), "--dopo", turno)
    dico("scritta la riga, il piano è completo", (rc, o) == (0, "completo"), o)
    rc, o = giro("strumenti/piano.py", "breve", f_piano, file_json("righe.json", {"Iris": [p["in_breve"]["Iris"][0], "Iris prova la terza canna."]}), "--dopo", turno)
    dico("una riga breve in italiano non passa, e il piano resta com'era", rc != 0 and "va scritta in inglese" in o and carica_piano(piu(turno, -4))["in_breve"]["Iris"][1] == "Iris proofs the third barrel.", o)
    # Davide scrive a mano la seconda casella di Gromm, per il Noon
    scritto = "You, Gromm, bring the third load of galena up to the terrace at noon. Then tell Kacia Binva aloud the count."
    caselle["Gromm"][1] = scritto
    a_mano.add(scritto)
    rc, o = rilette()
    in_piu = "Gromm: sul sito c'è una casella in più, che questo piano non prevede"
    dico("una casella in più si vede", rc == 1 and o == in_piu, o)
    rc, o = giro("strumenti/piano.py", "manca", f_piano, "--dopo", turno)
    dico("e il piano se la ricorda anche dopo", rc == 1 and o == in_piu, o)
    rc, o = giro("strumenti/pagina.py")
    dico("la pagina non si aggiorna finché resta aperta", rc != 0 and "casella in più" in o, o)
    rc, o = rilette("--in-piu", "Gromm")
    dico("detta voluta (di Davide), il piano si chiude", (rc, o) == (0, "completo"), o)
    rc, o = giro("strumenti/piano.py", "manca", f_piano, "--dopo", piu(turno))
    dico("oltre l'ultimo turno del piano non si dice «completo»", rc != 0 and "completo" not in o, o)


def prove(turno):
    """Tutte le prove e i controlli, nella copia, com'è dopo quel turno."""
    rc, o = giro("-m", "unittest", "discover", "-s", "strumenti", "-p", "test_*.py")
    fatte = re.search(r"Ran (\d+) tests", o)
    dico(f"tutte le prove dopo {turno}", rc == 0 and fatte, "\n".join(x for x in o.splitlines() if x.startswith(("FAIL", "ERROR", "AssertionError")))[:600])
    rc2, o2 = giro("strumenti/check.py")
    dico(f"autotest di check.py dopo {turno}", rc2 == 0 and "AUTOTEST OK" in o2, o2[-200:])
    rc3, o3 = giro("strumenti/manutenzione.py", "--controlla")
    dico(f"manutenzione --controlla dopo {turno}", rc3 == 0, o3[-300:])
    rc4, o4 = giro("strumenti/componenti.py", "--controlla")
    dico(f"componenti --controlla dopo {turno}", rc4 == 0, o4[-300:])
    return f"{fatte.group(1) if fatte else '?'} prove {'a posto' if rc == 0 else 'CON ERRORI'}, autotest {'a posto' if rc2 == 0 else 'NO'}, manutenzione {'a posto' if rc3 == 0 else 'NO'}, componenti {'a posto' if rc4 == 0 else 'NO'}"


def un_turno(turno, piena, con_prove, primo=False):
    """Il sito calcola il turno, poi il giro delle :35."""
    girati = {n: caselle[n][0] for n in ORDINE}
    assert all(girati.values()), f"{turno}: qualcuno è senza ordine"
    a_mano.difference_update(girati.values())
    for n in ORDINE:
        caselle[n] = [caselle[n][1], None]
    in_breve = {}
    for f in sorted((COPIA / "piani").glob("*.json"))[-8:]:
        if gear.TURNO.fullmatch(f.stem):
            p = json.loads(f.read_text(encoding="utf-8"))
            if turno in p.get("destinazioni", []):
                in_breve = {n: v[p["destinazioni"].index(turno)] for n, v in (p.get("in_breve") or {}).items() if len(v) > p["destinazioni"].index(turno)}
    citati = leggi_schede(turno, girati, piena)
    if piena:  # le schede si salvano prima del registro: un giro fermo qui non si chiude come se il turno non fosse girato
        rc, o = giro("strumenti/pagina.py")
        dico("con la lettura salvata e il registro ancora da scrivere il giro non si chiude", rc != 0 and "è rimasto a metà" in o and "non toccati" in o, o[-300:])
    chiuse = registra(turno, citati, in_breve, chiudi=primo)
    if turno.endswith("_02"):
        al_predawn(turno, piena)
    else:
        scrivi_ordini(turno, piena)
    if piena and turno.endswith("_14"):  # un fatto, un posto: un'attesa scaduta ferma la chiusura; lo stato scritto a mano non resta
        attese = COPIA / "attese.md"
        buone = attese.read_text(encoding="utf-8")
        attese.write_text(re.sub(r"\[scade \d{4}-\d\d-\d\d_\d\d\]", f"[scade {turno}]", buone, count=1), encoding="utf-8")
        rc, o = giro("strumenti/pagina.py")
        dico("un'attesa scaduta ferma la chiusura del giro", rc != 0 and "che è già girato" in o and "stato.md non toccati" in o, o[-300:])
        attese.write_text(buone.replace("| Cosa | Chi e dove |", "| Cosa | Chi |", 1), encoding="utf-8")
        rc, o = giro("strumenti/pagina.py")
        dico("e così una tabella delle attese con un'altra forma", rc != 0 and "Le attese hanno una forma sola" in o, o[-300:])
        attese.write_text(buone, encoding="utf-8")
        # le quantità stanno solo nelle scorte: un numero di scorta scritto nei progetti ferma la chiusura, e così una riga delle scorte che la pagina non leggerebbe
        for pagina_a_mano, guasta, atteso, nome in (
                (COPIA / "allineamenti" / "progetti.md", lambda t: t + "\nTest: 8 jars of strong soda at the laboratory.\n", "«8 jars of strong soda", "una quantità di scorta scritta nei progetti ferma la chiusura del giro"),
                (COPIA / "allineamenti" / "scorte.md", lambda t: t.replace("|---|---|---|---|---|\n", "|---|---|---|---|---|\n| Test | 3 jars |\n", 1), "questa riga di tabella non viene letta, ha 2 celle", "e così una riga delle scorte con tre celle in meno"),
                (COPIA / "allineamenti" / "scorte.md", lambda t: t.replace("|---|---|---|---|---|\n", "|---|---|---|---|---|\n| Prova | 3 jars | Sono al laboratorio | — | — |\n", 1), "la pagina è in inglese, e qui c'è «al»", "e così un testo della pagina rimasto in italiano"),
                (COPIA / "allineamenti" / "scorte.md", lambda t: t.replace("|---|---|---|---|---|\n", "|---|---|---|---|---|\n| Test | 3 jars | — | Vera, Midnight of the 28th | — |\n", 1), "«Midnight of the 28th» non si riconosce", "e così un turno nominato in un'altra forma")):
            buona = pagina_a_mano.read_text(encoding="utf-8")
            pagina_a_mano.write_text(guasta(buona), encoding="utf-8")
            rc, o = giro("strumenti/pagina.py")
            dico(nome, rc != 0 and atteso in o and "stato.md non toccati" in o, o[-400:])
            pagina_a_mano.write_text(buona, encoding="utf-8")
        (COPIA / "stato.md").write_text("# Stato\n\nScritto a mano, con un fatto che le altre pagine non dicono.\n", encoding="utf-8")
    if piena and turno.endswith("_02"):  # dopo un Pre-dawn le carenze di ieri non restano sulla pagina come se fossero di oggi
        scorte = COPIA / "allineamenti" / "scorte.md"
        buone = scorte.read_text(encoding="utf-8")
        scorte.write_text(re.sub(r"(?m)^(\*\*Shortages, )[^*]*", r"\g<1>" + piano.nome_turno(piu(turno, -24)), buone, count=1), encoding="utf-8")
        rc, o = giro("strumenti/pagina.py")
        dico("dopo un Pre-dawn le carenze della notte prima fermano la chiusura", rc != 0 and "il rapporto delle scorte è arrivato adesso" in o and "stato.md non toccati" in o, o[-300:])
        scorte.write_text(buone, encoding="utf-8")
    # la fonte di una scorta nomina il turno appena girato: sulla pagina la voce risulta aggiornata, le altre no
    scorte, fonte = COPIA / "allineamenti" / "scorte.md", f"Rehearsal, {piano.nome_turno(turno)}"
    testo, quante = re.subn(r"(?ms)(^## Scorte\n.*?^\|[-|: ]+\|\n\|[^|\n]*\|[^|\n]*\|[^|\n]*\|)[^|\n]*(\|)", lambda m: f"{m.group(1)} {fonte} {m.group(2)}", scorte.read_text(encoding="utf-8"), count=1)
    assert quante == 1, scorte
    scorte.write_text(testo, encoding="utf-8")
    rc, o = giro("strumenti/pagina.py")
    nuove = [v["fonte"] for v in pagina.tutte_le_scorte(json.loads((COPIA / "docs" / "dati.json").read_text(encoding="utf-8"))["scorte"]) if v["nuova"]]
    dico(f"la scorta detta in questo turno risulta aggiornata, le altre no ({turno})", rc == 0 and fonte in nuove and all(piano.nomina(x, turno) for x in nuove), nuove or o[-300:])
    scritto = (COPIA / "stato.md").read_text(encoding="utf-8")
    dico(f"lo stato lo scrive il programma ({turno})", rc == 0 and f"**Ultimo turno verificato** · {turno} ·" in scritto and "Scritto a mano" not in scritto, scritto[:200])
    dati = json.loads((COPIA / "docs" / "dati.json").read_text(encoding="utf-8"))
    attesi = [piu(turno)] + ([piu(turno, 8)] if turno.endswith("_22") else [])
    arrivano = [t["id"] for t in dati["turni"] if t["arriva"]]
    dico(f"pagina aggiornata dopo {turno}", rc == 0 and dati["turno"]["id"] == turno and arrivano == attesi and "@" not in json.dumps(dati["ratiba"]), o[-300:])
    if chiuse:
        voci = dati["macchine"]["voci"]
        rimesse = [v for v in voci if v["nome"] in [macchine_del_diario()[k]["bene"] for k in chiuse]]
        dico("sulla pagina le macchine rimesse sono «a posto», non più «non trovate» né da far nominare",
             len(rimesse) == len(chiuse) and all(v["stato"] == "viva" for v in rimesse) and not any(v["stato"] == "assente" for v in voci), rimesse)
    riga = prove(turno) if con_prove else "controlli della pagina e dei piani"
    print(f"{turno} {FASI[turno[-2:]]:<9} · {riga}" + (" · casi storti provati" if piena else ""))


def stato_del_repo_vero():
    """Per ogni file del repo vero, quando è stato cambiato l'ultima volta: alla fine deve essere tutto com'era."""
    return {str(f): f.stat().st_mtime_ns for f in VERA.rglob("*") if f.is_file() and ".git" not in f.parts and "__pycache__" not in f.parts}


if __name__ == "__main__":
    turno, fatti_turni, com_era = piu(risolto), 0, stato_del_repo_vero()
    print(f"Copia di prova in {COPIA}. Ultimo turno vero: {risolto}. Il gioco e il repo vero non si toccano.")
    while True:
        cambio = turno.endswith(("-01_02", "-01_06")) or (turno.endswith("_22") and piu(turno)[8:10] == "01")  # i tre giri a cavallo del mese
        un_turno(turno, piena=fatti_turni < 6, con_prove=fatti_turni < 6 or cambio, primo=fatti_turni == 0)
        fatti_turni += 1
        if fatti_turni >= 6 and ("--corta" in sys.argv or turno.endswith("-01_10") or fatti_turni > 240):
            break
        turno = piu(turno)
    dico("il repo vero non è stato toccato", com_era == stato_del_repo_vero())
    print(f"{fatti_turni} turni, {sum(esiti)} controlli a posto su {len(esiti)}." + ("" if all(esiti) else " QUALCOSA NON VA: vedi le righe «NO»."))
    shutil.rmtree(COPIA.parent, ignore_errors=True)
    sys.exit(0 if all(esiti) else 1)
