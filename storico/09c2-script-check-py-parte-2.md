# Avasta – Script di controllo dei prompt, il codice: parte 2 di 2 (09c2)

Seconda metà della copia esatta di `/home/claude/work/check.py` del 15 dicembre 2026 alle 21:37 (orologio): la funzione `check`, `stampa`, gli orari, `confronta` e l'autotest. La prima metà e le istruzioni per ricostruire lo script sono in **`09c`**: questo blocco va messo dopo quello di `09c`, con due righe vuote in mezzo.

```python
def check(P, turno="", sonno=None, dove=None, assenti=None, gear=None, dormono=None):
    """sonno = {personaggio: motivo} per le sole eccezioni al sonno GIA' DETTE A DAVIDE (veglia in missione, chi ha vegliato
    la notte, chi il resoconto dice sfinito). Senza eccezione dichiarata un 'sleep' o 'rest' fuori dal turno di sonno blocca il batch.
    dove = {personaggio: zona} dal controllo del mondo: chi e' fuori casa comincia con 'Staying in [zona]' o col viaggio.
    assenti = abitanti fuori zona in questo batch (se non dato vale ASSENTI).
    gear = {personaggio: artefatti e oggetti col nome della sua scheda, letti dal sito (20)}: un oggetto ordinato come suo deve esserci.
    dormono = abitanti che dormono in questo turno (se non dato: tutti al Pre-dawn, nessuno negli altri turni)."""
    ok = True
    sonno = sonno or {}
    assenti = ASSENTI if assenti is None else assenti
    if dormono is None:
        dormono = list(ABITANTI) if turno.lower().startswith("pre") else []
    tn = turno.lower()
    ecc, bloc = [], []
    tutto = " ".join(P.values())
    for k, t in P.items():
        nomi_k = [n for n in re.split(r"[+ ,/]+", k) if n]
        bad = set(re.findall(r"[^A-Za-z0-9 .,'!?]", t))
        fr = _frasi(t)
        probs = []
        if len(t) > 495: probs.append(f"lungo {len(t)}")
        if bad: probs.append(f"caratteri {bad}")
        if len(fr) > 3: probs.append(f"{len(fr)} frasi: al massimo 3 ordini (passa solo se due frasi sono un ordine solo)")
        if '  ' in t: probs.append("doppio spazio")
        if t != t.strip(): probs.append("spazio in testa o in coda")
        low = t
        for lab in LABEL_OK: low = low.replace(lab, "")
        low = re.sub(r"\b(go|goes|walk|ride) " + DIREZ + r" to (?=" + ZONE + ")", "go to ", low, flags=re.I)
        dorme = False
        for pat, msg, tag in LINT:
            if tag == "nonpredawn":
                m = re.search(pat, low, re.I)
                dorme = dorme or bool(m)
                if tn.startswith("pre"):
                    if m and any(n in SONNO_DI for n in nomi_k):
                        probs.append(f"REGOLA: {k} non dorme al Pre-dawn, dorme al {SONNO_DI[nomi_k[0]]} (02d 24)")
                    continue
                if any(n in SONNO_DI and tn.startswith(SONNO_DI[n].lower()) for n in nomi_k):
                    if m: ecc.append(f"{k}: dorme al {SONNO_DI[nomi_k[0]]} (sua regola, 02d 24)")
                    continue
                if m:
                    if k in sonno:
                        ecc.append(f"{k}: {sonno[k]}")
                        continue
                    bloc.append(k)
                    probs.append(f"BLOCCO SONNO: '{m.group(0)}' fuori dal Pre-dawn senza eccezione detta a Davide. Regola 02c 15: Midnight di lavoro vero, sonno solo al Pre-dawn")
                continue
            m = re.search(pat, low, re.I)
            if m: probs.append(f"REGOLA: {msg} ('{m.group(0)}')")
        # chi dovrebbe dormire in questo turno e non dorme: eccezione da dire a Davide
        if tn.startswith("pre") and not dorme and not any(n in SONNO_DI for n in nomi_k):
            if k in sonno: ecc.append(f"{k}: non dorme al Pre-dawn ({sonno[k]})")
            else: probs.append("REGOLA: al Pre-dawn non dorme: e' un'eccezione (veglia in missione) da dire a Davide e da mettere in sonno={} (02c 15)")
        if any(n in SONNO_DI and tn.startswith(SONNO_DI[n].lower()) for n in nomi_k) and not dorme:
            if k in sonno: ecc.append(f"{k}: non dorme nel suo turno di sonno ({sonno[k]})")
            else: probs.append(f"REGOLA: {k} dorme al {SONNO_DI[nomi_k[0]]} (02d 24): se viaggia o veglia e' un'eccezione da dire a Davide (sonno={{}})")
        if re.search(r"\bsleep until (dawn|noon)\b", t, re.I) and len(fr) < 2:
            probs.append("SONNO SENZA LAVORO: prima della frase di sonno serve una cosa breve e utile (02c 15), oppure dire a Davide perche' no")
        if re.search(r"\b(read|reading) the wind\b", t, re.I) and "shimmer" not in t.lower():
            probs.append("REGOLA: chi mira legge vento, luce e tremolio: manca 'light and air shimmer' (02c 16)")
        if re.search(r"\b(rounds|cartridges?|bullets?|ammunition|ammo)\b", t, re.I) and "armor piercing" not in t.lower():
            probs.append("REGOLA: colpi senza 'armor piercing' (direttiva: solo armor piercing)")
        # artefatti: effetto, ritorno nello zaino, nome intero, Ray Gun a mano nuda, niente misure
        for nome, (segno, frase) in EFFETTI.items():
            if re.search(nome, t) and not re.search(segno, t, re.I):
                # 14 dic, 15:20: un passaggio o un pezzo che si porta non e' un uso (02a D: l'effetto solo quando l'artefatto lavora)
                _usi = [f for f in fr if re.search(nome, f) and (re.search(r"\b(use|uses|using|pour|pours|pouring)\b", f, re.I) or not re.search(
                    r"\b(give|gives|giving|take from|takes from|taking from|to keep|keeping (it|them|both)|slot to hold|in its dry cloth|back in your pack|in (your|his|her) own pack)\b", f, re.I))]
                if _usi:
                    probs.append(f"REGOLA: {nome.replace('?', '')} senza il suo effetto, se lo si usa ('{frase}', 02d 27)")
        if re.search(r"Light Glass", t):
            if any(n in ELFI for n in nomi_k) and re.search(r"\b(making|make|makes|turning|turns) (the )?dark\w* (\w+ )?(bright|glow)|dark (areas|spaces|rooms?) (appear|look|glow)", t, re.I):
                probs.append("REGOLA: Light Glass che rende chiaro il buio a un'elfa: doppia la vista notturna; per le elfe solo il calore (Davide, 11 dic, 14:57)")
        m = re.search(RITORNO, t)
        if m and re.search(r"\bthe Brak\b", t) and m.group(0).startswith("Repel"):
            m = None          # 02a F: le quattro pietre restano nelle tasche degli angoli del Brak
        if m and not re.search(r"\bpacks?\b", t, re.I):
            probs.append(f"REGOLA: {m.group(0)} usato fuori dallo zaino: deve tornarci nello stesso blocco, col nome intero (02d 22 e 24)")
        if m and re.search(r"\b(the|your|her|his|its) (lens|sphere|mirror|cube|stones?|sheet|plate)\b", t):
            probs.append("REGOLA: nome intero dell'artefatto, mai 'the lens' o 'the stone' (02d 24)")
        if re.search(r"\bRay Guns?\b", t) and re.search(r"\b(fire|fires|firing|shoot|shoots|shooting|shot|shots)\b", t, re.I) and not re.search(r"\bbare\b", t, re.I):
            probs.append("REGOLA: Ray Gun che spara senza 'in your bare hand' (direttiva; 13b, 8 dic)")
        for x in fr:
            if (re.search(RITORNO, x) or re.search(r"\bRay Guns?\b|\bLight Glass\b|\balien\b", x)) and re.search(r"\b(measur\w*|weigh\w*|galvanometer)\b", x, re.I):
                probs.append("REGOLA: niente misure degli artefatti: farne descrivere natura e funzionamento (02d 26)")
            if re.search(NPC, x) and re.search(ALIENO, x, re.I):
                probs.append(f"REGOLA: abitante e oggetto alieno nella stessa frase: gli oggetti alieni solo ai nostri (02c 20) ('{re.search(NPC, x).group(0)}')")
            if re.search(ALIENO, x, re.I) and re.search(r"\b(chest|crate|shelf|sack|box)\b", x, re.I) and not re.search(r"\bpacks?\b", x, re.I):
                probs.append("REGOLA: oggetto alieno e contenitore senza 'pack': il bottino va nello zaino (02c 19-20)")
        # 15 dic, 18:50 (Davide: "smettiamo di dire 'senza utilizzare gli artefatti alieni' di continuo"): la frase si scrive
        # solo dove un pezzo alieno potrebbe davvero prendere il posto di quello che stiamo costruendo (motori, celle,
        # control unit, sensori, rele', pompe, batterie, circuiti). Altrove non serve e mangia caratteri.
        _sostituibile = re.search(r"\b(motors?|cells?|control units?|sensors?|relays?|pumps?|batter\w+|circuit\w*|dynamos?)\b", t, re.I)
        # ... ma non quando il pezzo nostro e' gia' nominato per nome ("Julia's ninth electric motor", "a new electric motor"):
        # li' la sostituzione e' gia' esclusa dall'ordine stesso (15 dic, 18:50)
        if _sostituibile and re.search(r"\b(a new|your own|[A-Z][\w']*'s (first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)) [\w ]{0,20}(motor|cell|unit|pump|dynamo)", t):
            _sostituibile = None
        if any(n in PEZZI_ALIENI for n in nomi_k) and _sostituibile and re.search(COSTRUISCE, t, re.I) and not re.search(r"keeping (your alien pieces in your pack|them packed there)|using none of your alien pieces", t, re.I) \
                and not re.search(RITORNO, t) and not re.search(r"\bRay Guns?\b", t):
            probs.append("REGOLA: costruisce con pezzi alieni unici nello zaino: manca 'keeping your alien pieces in your pack' (02d 22; dal 14 dic: 'using none' li faceva lasciare nella stanza)")
        if any(e in nomi_k for e in ESECUTORI) and re.search(r"\b(scorpions?|snakes?|spiders?|venom\w*)\b", t, re.I):
            probs.append("REGOLA: esecutore e animale velenoso: niente cattura di animali vivi, niente lavoro di fino o pericoloso (02c 20)")
        for p in PARTITI:
            if re.search(r"\b" + p + r"\b", t): probs.append(f"REGOLA: {p} e' partito o da ignorare: niente deleghe ne' blocchi per lui (02d 24)")
        for a in assenti:
            if re.search(r"\b" + a + r"\b", t): probs.append(f"REGOLA: {a} e' fuori zona: nessuna delega possibile finche' non torna")
        # viaggi
        viaggio = [i for i, x in enumerate(fr) if re.search(r"\b(go|goes|walk|ride) " + DIREZ + r"\b", x, re.I)]
        vg = re.search(VIAGGIO, t, re.I)
        if viaggio and not vg:
            probs.append("REGOLA: viaggio senza il nome della zona (go north to Cliffs Foot, ...)")
        if viaggio and viaggio[0] > 0:
            if viaggio[0] == len(fr) - 1:
                probs.append("REGOLA: lavoro prima del salto: riesce solo se il confine e' vicino e il lavoro e' breve (da casa verso nord, dentro e fuori dalla nave); attraversare una regione riempie il turno (02e 29). Si usa dicendolo a Davide")
            else:
                probs.append("REGOLA: il viaggio e' in mezzo al blocco: cio' che sta dopo slitta al turno seguente (02e 29)")
        elif viaggio and len(fr) > 1:
            probs.append("REGOLA: dopo il viaggio ci sono altre frasi: slittano al turno seguente (va bene solo se voluto)")
        altri = [n for n in NOSTRI if n not in nomi_k and re.search(r"\b" + n + r"\b", t)]
        fv = fr[viaggio[0]] if viaggio else ""
        lavoro_v = bool(viaggio and re.search(LAVORO_IN_VIAGGIO, fv, re.I))
        if lavoro_v:
            probs.append("REGOLA: raccolta o lavoro dentro la frase del viaggio: mangia il tempo del cammino e il confine non viene passato (2-3 dic). Prima fai qui, poi vai (02e 29)")
        solo_con_altro = bool(vg and viaggio and len(nomi_k) == 1 and not altri and not re.fullmatch(r"\s*" + VIAGGIO + r"\.?\s*", fv, re.I))
        # posizioni (controllo del mondo)
        if dove is not None:
            st = re.match(r"Staying in (?:the )?(" + ZONE_NOMI + r")\b", t)
            for n in nomi_k:
                z = dove.get(n)
                if not z:
                    probs.append(f"POSIZIONE: manca {n} in dove={{}}")
                    continue
                if z != CASA and not st and not (vg and viaggio):
                    probs.append(f"REGOLA: {n} e' in {z}, fuori casa: il blocco comincia con 'Staying in {z}' oppure col viaggio (02c 18)")
                if st and st.group(1) != z:
                    probs.append(f"REGOLA: il blocco dice 'Staying in {st.group(1)}' ma {n} e' in {z}")
                if vg and "Inside Crashed UFO" not in (z, vg.group(4)):
                    d = VICINE.get((z, vg.group(4)))
                    if d is None: probs.append(f"REGOLA: da {z} a {vg.group(4)} non risulta un confine (01): un salto di zona per turno")
                    elif d != vg.group(2).lower(): probs.append(f"REGOLA: da {z} a {vg.group(4)} si va a {d}, non a {vg.group(2)} (01)")
        elif re.match(r"Staying in ", t) and not re.match(r"Staying in (?:the )?(" + ZONE_NOMI + r")\b", t):
            probs.append("REGOLA: 'Staying in' senza un nome di zona conosciuto")
        if dove and re.search(r"L\.U\.N\.A\.", t) and any(dove.get(n) not in (None, CASA) for n in nomi_k):
            probs.append("REGOLA: L.U.N.A. nominata fuori casa: niente segreti nei prompt fuori regione (02b 5)")
        # note: non bloccano, ma si leggono
        nota = ""
        # --- 15 dic, 20:59 (Davide: "Non puoi finire il lavoro adesso?"): i tre controlli che mancavano (21b; 02a principi 1, 3 e 10)
        # 1) ogni oggetto ordinato come suo sta sulla scheda di chi lo usa: gear = {personaggio: testo del Gear letto dal sito (20)}
        if gear is not None:
            for _n in nomi_k:
                _g = gear.get(_n)
                if _g is None:
                    nota += f" | NOTA: GEAR: manca la scheda di {_n} in gear={{}}"
                    continue
                _gl, _gia = _g.lower(), set()
                for _f in fr:
                    if re.search(r"\bgives? you\b|\b(take|taking)( first)? from\b", _f, re.I):
                        continue          # lo riceve in questo turno: non e' ancora sulla scheda
                    for _m in re.finditer(GEAR_RE, _f, re.I):
                        _base = _m.group(1)
                        _c = _base.lower()
                        if _c in _gia or _c in _gl:
                            continue
                        if _c == "repel stone" and re.search(r"\bthe Brak\b", _f):
                            continue      # le quattro pietre stanno nelle tasche degli angoli del Brak
                        _gia.add(_c)
                        _suo = (re.search(r"\b(your|own)\b[^.,]{0,40}$", _f[:_m.start()], re.I)
                                or re.match(r"s?\b[^.,]{0,25}\bin your\b", _f[_m.end(1):], re.I))
                        if _suo:
                            probs.append(f"REGOLA: GEAR: {_base} non e' sulla scheda di {_n}: si ordina solo cio' che la scheda gli da' (02a principio 1). Se lo riceve in questo turno, il passaggio va scritto nei due blocchi")
                        else:
                            nota += f" | NOTA: GEAR: {_base} nominato ma non e' sulla scheda di {_n}: va bene solo se e' di un altro"
        # 2) passaggi fra i nostri: scritti nei due blocchi, con lo stesso oggetto (02a principio 3; 13b regola 3)
        if len(nomi_k) == 1 and k in NOSTRI:
            for _n in NOSTRI:
                if _n == k:
                    continue
                _da = [_f for _f in fr if re.search(DAI + _n + r"\b", _f)]
                _prende = r"\b%s gives you\b|\b([Tt]ake|[Tt]aking)( first)? from %s\b"
                if _da:
                    if _n not in P:
                        nota += f" | NOTA: PASSAGGIO a {_n}, che non e' in questo batch: controllare a mano il suo blocco"
                    elif not re.search(_prende % (k, k), P[_n]):
                        probs.append(f"REGOLA: PASSAGGIO scritto da un lato solo: {k} da' a {_n}, ma nel blocco di {_n} manca '{k} gives you' (02a principio 3)")
                    else:
                        _ogg = set(_m.group(1).lower() for _f in _da for _m in re.finditer(GEAR_RE, _f, re.I))
                        _manca = sorted(o for o in _ogg if o not in P[_n].lower())
                        if _manca:
                            probs.append(f"REGOLA: PASSAGGIO con parole diverse: {', '.join(_manca)} sta nel blocco di {k} ma non in quello di {_n} (stesse parole nei due blocchi)")
                    if not re.search(r"\bown pack\b", " ".join(_da), re.I):
                        nota += " | NOTA: PASSAGGIO senza 'to keep in her own pack': mostrare non e' dare"
                if re.search(_prende % (_n, _n), t):
                    if _n not in P:
                        nota += f" | NOTA: PASSAGGIO da {_n}, che non e' in questo batch: controllare a mano il suo blocco"
                    elif not re.search(DAI + k + r"\b", P[_n]):
                        probs.append(f"REGOLA: PASSAGGIO scritto da un lato solo: {k} riceve da {_n}, ma nel blocco di {_n} manca 'give {k} ...' (02a principio 3)")
            if re.search(r"\b([Tt]ake|[Pp]ut|[Pp]ack)\b[^.]*\b(she|he|they) gives? you\b", t):
                nota += " | NOTA: PASSAGGIO con un pronome: scrivere il nome di chi da' ('Aeryth gives you'), cosi' lo script controlla l'altro blocco"
        # 3) nessuna delega a un abitante che dorme (02a principio 10; Gromm, Morning del 15: Arzazi addormentato)
        for _a in dormono:
            for _f in fr:
                if re.search(r"\b" + _a + r"\b", _f) and not re.search(r"\b(at|by|for) (first light|dawn)\b|\bwhen (he|she|they) wakes?\b|\bin the morning\b", _f, re.I):
                    probs.append(f"REGOLA: {_a} dorme in questo turno: nessuna delega a chi dorme (02a principio 10). Nominare chi e' sveglio, o dare la consegna per l'alba ('at dawn')")
                    break
        if ("Nyx" in nomi_k and not re.search(r"sense of smell|smelling|sniffing", t, re.I)
                and re.search(r"\b(stores|jars|hides|tanning|must|dishes|cell|gas|vent|vents|fissure|crack|cracks|water|spring|insulation|grease)\b", t, re.I)):
            nota += " | NOTA: Nyx in una faccenda dove il fiuto dice qualcosa: 'with your directional sense of smell' (02a D, 15 dic)"
        if (re.search(r"\b(check|checks|checking|inspect|inspects|inspecting|test|tests|testing|find (every|the) (leak|fault|crack)|leaks?|cools?|cooling|overheat\w*|runs? hot|hot spots?)\b", t, re.I)
                and not re.search(r"Light Glass", t)
                and any(_n in LIGHT_GLASS for _n in nomi_k)):
            nota += " | NOTA: controlla o prova qualcosa e ha una Light Glass: un guasto che scalda si vede senza smontare (02a D, 15 dic)"
        # 14 dic, 10:44-10:46 (Davide: "Hai delle Direttive? Durin puo' fare molte cose"): turno pieno e lavoro vero, come REGOLA
        _veglia = bool(re.search(r"\b(keep watch|stand guard|on guard|watch from|watch until|fire on sight)\b", t, re.I))
        _esente = bool(re.search(r"\bsleep\b", t, re.I)) or bool(vg) or _veglia
        if _veglia:
            if not re.search(r"from cover to cover", t, re.I):
                probs.append("REGOLA: veglia senza il giro: 'from cover to cover'. Di guardia ci si sposta, non si sta fermi in un punto (Davide, 15 dic 14:14; 02a2 B7)")
            if not re.search(r"within call", t, re.I):
                probs.append("REGOLA: veglia senza 'within call': deve restare a portata di voce (02a2 B7)")
            if not re.search(r"\bwake\b", t, re.I) and not re.search(r"fire on sight", t, re.I):
                probs.append("REGOLA: veglia senza modalita': o la sveglia con un nome (allerta) o 'fire on sight' con la classe del bersaglio (per uccidere) (02a2 B7, 15 dic)")
        _aperto = bool(re.search(r"\bas (much|many)\b[^.]*?\bas you can\b|\b(all shift|the whole shift|until dusk|until nightfall)\b|\bevery\b[^.]*\bthey ask for\b", t, re.I))
        _fuori = bool(dove and any(dove.get(n) not in (None, CASA) for n in nomi_k))
        if not _esente and not _aperto and len(t) <= 380:
            if len(fr) < 3:
                probs.append(f"REGOLA: turno non pieno, {len(fr)} frase/i e {495 - len(t)} caratteri liberi: un altro ordine (seguito di un lavoro avviato) o un 'as much as you can' (00b; 14 dic 10:46)")
            else:
                nota += f" | NOTA: tre frasi ma {495 - len(t)} caratteri liberi: gli ordini riempiono il turno?"
        if not _esente and not _fuori and not re.match(r"Staying in ", t):
            _senza_deleghe = re.sub(r"\b(?:[Aa]sk|[Tt]ell|[Hh]ave|[Gg]et)\s+(?:[A-Z][\w']*\s+)+(?:in [A-Z][\w ]{0,30}? )?to\b[^.]*?(?=, and |\.|$)", " ", t)
            if not re.search(PRODUCE, _senza_deleghe, re.I):
                probs.append("REGOLA: nessun lavoro che produce, solo richieste, segni o controlli: un lavoro suo nel suo ramo (15), partendo da cio' che c'e' (12) (00b; 14 dic 10:46)")
        # 14 dic, 14:40 (Varrik, Afternoon: tre punte di lancia senza asta): attrezzo o arma col manico si ordina "with its haft of [materiale]" (02a B5)
        for _f in fr:
            if (re.search(r"\b(forge(?!\s+(terrace|hearth|stores|fire|floor|bench))|forges|forging|make|makes|making|hammer|hammers|hammering|cast|casts|casting)\b", _f, re.I)
                    and re.search(r"\b(spears?|spearheads?|hatchets?|axes?|picks?|pickaxes?|mattocks?|hoes?|adzes?)\b", _f, re.I)
                    and not re.search(r"\b(hafts?|shafts?|handles?|helves?)\b", _f, re.I)):
                probs.append("REGOLA: attrezzo o arma col manico senza il manico: 'with its haft of [materiale]' (02a B5; Varrik, Afternoon del 14: punte di lancia senza asta)")
                break
        # 15 dic, 10:12 (Davide: il carretto si chiama the Brak e si nomina con le sue proprieta')
        if re.search(r"\bRepel Cart\b", t, re.I):
            probs.append("REGOLA: il carretto si chiama the Brak: 'the Brak, your hovering cart' (02a F; 15 dic 10:12)")
        if re.search(r"\bBrak\b", t) and not re.search(r"\bBrak, your hovering cart\b", t):
            probs.append("REGOLA: the Brak senza la sua proprieta': 'the Brak, your hovering cart' (02a F; 15 dic 10:12)")
        # 15 dic (Iris e Lollino hanno acceso il carbone con 'forge hearth' nel blocco): direttiva del 7 dic
        if re.search(r"\bforge hearth\b|\bcharcoal\b|\bseasoned logs\b", t, re.I) and not re.search(r"\b(kiln|ash|cooling|anneal)\w*\b", t, re.I):
            probs.append("REGOLA: fuoco a legna o carbone: scrivere 'at the electric arc forges' (02a F, direttiva del 7 dic; 15 dic: Iris e Lollino hanno acceso il carbone)")
        # 15 dic, Noon (Aeryth ha fuso lo stagno 'to the lit charcoal main forge hearth'): dove si scalda va nominato.
        # 15 dic, Afternoon (Iris ha temprato 'in the hearth and water trough'): anche tempra, rinvenimento e ricottura
        # sono scaldare un metallo, e senza il posto il narratore accende un focolare.
        _posto_caldo = re.search(r"\b(electric arc forge|arc forges|big arc furnace|Great Magma Furnace|brick kiln|kiln)\b", t, re.I)
        if not _posto_caldo:
            for _f in fr:
                if (re.search(r"\b(melt|melts|melting|smelt|smelts|smelting|cast|casts|casting|forging|hammer|hammers|"
                              r"harden|hardens|hardening|temper|tempers|tempering|anneal|anneals|annealing|"
                              r"quench|quenches|quenching|heat treat|case harden|"
                              r"heat(?! bloom)|heats|heated|heating|glowing hot|red hot|white hot)\b", _f, re.I)
                        and re.search(r"\b(tin|lead|copper|iron|steel|bronze|brass|alumina|ingots?|galena|bauxite|ore|blades?|helmets?|spearheads?|"
                                      r"tools?|blanks?|drills?|bits?|taps?|dies?|cutters?|chisels?|punches|springs?)\b", _f, re.I)):
                    probs.append("REGOLA: si scalda, si fonde o si tratta a caldo senza dire dove: 'at the electric arc forges' o 'in the big arc furnace', se no il narratore usa il focolare a carbone (15 dic, Noon: Aeryth; Afternoon: Iris ha temprato nel 'hearth')")
                    break
        if re.search(r"that melts rock\b|melts craters in iron|punches through metal|craters rock", t, re.I):
            probs.append("REGOLA: frase vecchia del Ray Gun. Dal 15 dicembre e' 'that melts clean through anything', o 'that melts anything a valley away' per uno sparo lungo. Il Ray Gun fonde, non craterizza (Davide, 15 dic 13:55) (13b)")
        if re.search(r"\bRay Guns?\b", t) and not re.search(r"that melts|crater|punches", t, re.I) and len(t) <= 465:
            nota += " | NOTA: c'e' spazio per l'effetto del Ray Gun: 'that melts clean through anything', o 'that melts anything a valley away' se lo sparo e' lungo (13b, 15 dic)"
        _viste = set()
        for _n in nomi_k:
            _rz = _razza(_n)
            if not _rz:
                continue
            for _quando, _parola, _come in DOTI[_rz]:
                if _come in _viste:
                    continue
                if re.search(_quando, t, re.I) and not re.search(_parola, t, re.I):
                    _viste.add(_come)
                    nota += f" | NOTA: dote di razza non scritta dove serve: '{_come}' (02a parte D, parole della scheda)"
        if re.search(r"Light Glass", t) and not re.search(r"\buse (your|the) Light Glass plate( in your goggles)? to (see|find|look)", t, re.I):
            nota += " | NOTA: la Light Glass si ordina con verbo e scopo, 'Use your Light Glass plate to see...' (Davide, 11 dic, 15:00)"
        if re.search(r"\bnight vision\b", t, re.I) and not re.match(r"Staying in ", t) and not vg and re.search(r"\b(lathe|bench|forge|furnace|workshop|mill|kiln)\b", t, re.I):
            nota += " | NOTA: vista al buio in un lavoro d'officina: una dote si scrive solo se serve all'azione (02a D)"
        if solo_con_altro and not lavoro_v:
            nota += " | NOTA: viaggio da solo con altro nella frase: va bene solo cio' che non costa tempo (che cosa porta, 'taking first' di cose gia' pronte, come si muove, che cosa osserva) (02e 29)"
        fuori = bool(vg) or bool(dove and any(dove.get(n) not in (None, CASA) for n in nomi_k))
        if fuori and not dorme and not re.search(ATTENTI, t, re.I):
            zd = ([vg.group(4)] if vg else []) + ([dove.get(n) for n in nomi_k if dove.get(n)] if dove else [])
            if any(z not in ZONE_CORTE for z in zd):
                nota += " | NOTA: fuori casa senza attenzione ai pericoli (11 dic, 12:02): zona pericolosa o mai vista, forma piena: i sensi e il posto da evitare con le parole dei resoconti (02e 30)"
            else:
                nota += " | NOTA: fuori casa senza attenzione ai pericoli (11 dic, 12:02): zona conosciuta, bastano poche parole ('your senses keeping you clear of every danger')"
        ok &= not probs
        print(f"{k:8s} len={len(t):3d} frasi={len(fr)} {'OK' if not probs else ' | '.join(probs)}{nota}")
    print("TUTTO OK" if ok else "DA RIVEDERE (le righe REGOLA vanno lette una per una con la regola: possono essere volute, e allora si dicono a Davide; un BLOCCO SONNO no)")
    if not tn.startswith("pre") or ecc:
        print("SONNO (riga da scrivere a Davide in cima al batch): " + ("NON CONSEGNARE, sonno fuori regola per " + ", ".join(bloc) if bloc else "eccezioni: " + "; ".join(ecc) if ecc else "regola rispettata, nessuno dorme fuori dal Pre-dawn"))
    if len(P) >= 5:
        nomi = set(n for k in P for n in re.split(r"[+ ,/]+", k))
        manca = [n for n in NOSTRI if n not in nomi]
        if manca: print("PERSONAGGI senza blocco: " + ", ".join(manca))
        chiavi = [k for k in P if k in ORDINE]
        if chiavi != [n for n in ORDINE if n in chiavi]: print("ORDINE: i blocchi non sono nell'ordine dell'app (stampa() li rimette in ordine)")
        senza = [a for a in ABITANTI if a not in assenti and not re.search(r"\b" + a + r"\b", tutto)]
        if tn.startswith("pre"): print("DELEGHE: al Pre-dawn gli abitanti dormono; una delega si da' solo a chi lavora la notte o per l'alba (02c 18)")
        else: print("DELEGHE: " + ("abitanti presenti mai nominati nel batch: " + ", ".join(senza) + " (una delega a ognuno, con nome e cosa esatta: 02c 20)" if senza else "tutti gli abitanti presenti sono nominati; controllare che ognuno abbia una cosa esatta da fare, data da chi gli sta accanto")
              + (" | fuori zona: " + ", ".join(assenti) if assenti else ""))
        if dove is None: print("POSIZIONI: non date. Passare dove={personaggio: zona} dal controllo del mondo (02a A3)")
    if tn.startswith("mid"):
        print("CONSIGLIO: c'e' un progetto grande, nuovo o irreversibile da discutere stanotte? (02c 15)")
        print("NOTTE: dopo questi resoconti si consegnano insieme Pre-dawn e Morning; proporre anche il Noon di sicurezza (10)")
    if tn.startswith("noon") or tn.startswith("morn"):
        print("MATTINA: la lista delle cose in attesa e' andata a Davide oggi, in poche righe?")
    if gear is None and len(P) >= 5:
        print("GEAR: schede non date. Passare gear={personaggio: artefatti e oggetti col nome, letti dal sito (20)}: senza, lo script non vede se un oggetto nominato c'e' davvero")
    print("REGOLE: spuntare ogni blocco sui sedici principi di 02a, sui modelli di 02a2 e su doti e artefatti di 02a3; 02b, 02c, 02d e 02e per il perche' e nei dubbi.")
    print("ATTESE: rileggere il documento 10 (cose in attesa). Cio che scade in questo turno va in un prompt, dentro un ordine di lavoro, con etichetta e posto.")
    print("INVENTARIO: rileggere il documento 12 (che cosa c'e', a che cosa serve, dove sta) e aggiornarlo dopo ogni giro di resoconti.")
    return ok


def stampa(P, turno, casella=None, solo=None):
    """Blocchi pronti da consegnare: nome intero, turno, casella e conteggio sopra ogni blocco, un blocco di codice su una riga,
    nell'ordine dell'app. solo = lista di personaggi per un blocco sostitutivo ('Sostituisci il blocco di X')."""
    casella = casella or CASELLE.get(turno.lower())
    fence = "`" * 3
    chiavi = [n for n in ORDINE if n in P] + [k for k in P if k not in ORDINE]
    out = []
    for k in chiavi:
        if solo and k not in solo: continue
        testa = f"**{NOMI.get(k, k)}** · {turno} · casella {casella} · {len(P[k])}"
        if solo: testa = f"**Sostituisci il blocco di {k}**\n\n" + testa
        out.append(f"{testa}\n{fence}\n{P[k]}\n{fence}")
    return "\n\n".join(out)


MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"]


def ora():
    return datetime.datetime.now(_TZ)


def adesso():
    """L'ora dell'orologio, in ora di Dublino, pronta per un'intestazione: "l'11 dicembre 2026 alle 11:45"."""
    n = ora()
    art = "l'" if n.day in (1, 8, 11) else "il "
    return f"{art}{n.day} {MESI[n.month - 1]} {n.year} alle {n:%H:%M}"


def controlla_orari(path, righe=40):
    """Segnala, nelle prime righe di un documento, gli orari nel futuro rispetto all'orologio (orari scritti a stima)."""
    n = ora()
    pat = re.compile(r"(\d{1,2}) (" + "|".join(MESI) + r")(?: (\d{4}))?([^.;\n]{0,80}?)\b(\d{1,2}):(\d{2})\b")
    fuori = []
    for i, riga in enumerate(open(path, encoding="utf-8").read().split("\n")[:righe], 1):
        for m in pat.finditer(riga):
            try:
                d = datetime.datetime(int(m.group(3) or n.year), MESI.index(m.group(2)) + 1, int(m.group(1)), int(m.group(5)), int(m.group(6)), tzinfo=_TZ)
            except ValueError:
                continue
            if d > n + datetime.timedelta(minutes=2):
                fuori.append(f"riga {i}: '{m.group(0)[:70]}' e' nel futuro (adesso: {n:%d/%m %H:%M})")
    print(f"ORARI {path}: " + ("; ".join(fuori) if fuori else f"nessun orario nel futuro nelle prime {righe} righe (adesso: {n:%H:%M})"))
    return not fuori


def confronta(*path_doc, path_script=None):
    """La copia dello script nei documenti 09c (parte 1) e 09c2 (parte 2), dati in ordine, e' uguale a questo file?
    Le parti si uniscono con due righe vuote in mezzo."""
    parti = []
    for p in path_doc:
        m = re.search(r"`{3}python\n(.*?)\n`{3}", open(p, encoding="utf-8").read(), re.S)
        parti.append(m.group(1).strip("\n") if m else "")
    s = open(path_script or __file__, encoding="utf-8").read()
    uguale = bool(parti) and all(parti) and "\n\n\n".join(parti).strip() == s.strip()
    print("CONFRONTO: " + ("la copia nei documenti e' uguale allo script" if uguale else "DIVERSI: i documenti 09c e 09c2 e lo script non coincidono (ricopiare e ricontrollare)"))
    return uguale


def autotest():
    """Ogni controllo deve scattare sul suo esempio sbagliato, e un blocco buono deve passare. Da lanciare in ogni sessione nuova."""
    _DA_AERYTH = "Give Iris one of your Frozen Embers to keep in her own pack. Then wire the second hotplate on the upper forge terrace, as many as you can."
    _A_IRIS = "Take the Frozen Ember Aeryth gives you to keep in your own pack. Then turn lathe tool blanks from chromium steel on the new metal lathe, as many as you can."
    casi = [
        ({"Nyx": "Go east to Bright Jungle, gathering shells on the way."}, dict(turno="Afternoon", dove={"Nyx": "Wild Shore"}), "lungo la strada"),
        ({"Nyx": "Go north to Bright Jungle."}, dict(turno="Evening", dove={"Nyx": "Wild Shore"}), "si va a east"),
        ({"Nyx": "Go east to Volcanic Mouth."}, dict(turno="Evening", dove={"Nyx": "Wild Shore"}), "non risulta un confine"),
        ({"Nyx": "Go east to Dire Jungle, gathering resin from every tree you pass."}, dict(turno="Evening", dove={"Nyx": "Bright Jungle"}), "dentro la frase del viaggio"),
        ({"Nyx": "Fill your woven bark basket with shells. Then go east to Bright Jungle."}, dict(turno="Evening", dove={"Nyx": "Wild Shore"}), "lavoro prima del salto"),
        ({"Aeryth": "Staying in Inside Crashed UFO, look through your Light Glass plate and call what you see."}, dict(turno="Noon"), "Light Glass senza"),
        ({"Aeryth": "Staying in Inside Crashed UFO, hide in the green cloud of your Mist Stone."}, dict(turno="Noon"), "deve tornarci"),
        ({"Durin": "With your structural intuition read the lower deck and lead the team on."}, dict(turno="Noon", dove={"Durin": "Inside Crashed UFO"}), "Staying in Inside Crashed UFO"),
        ({"Varrik": "Forge three light steel shields for Kacia Binva, Arzazi and Aron."}, dict(turno="Afternoon"), "turno non pieno"),
        ({"Aeryth": "Use your Light Glass plate from the gate apron on the strong room, telling Vera aloud whether Drone 43 is calm. Then wire alarm bells in Zone D to the contact switches of both gates, as many as you can."}, dict(turno="Evening"), "senza il suo effetto"),
        ({"Varrik": "Keeping your alien pieces in your pack, count every kind of salvage on the inner apron. Then forge for each of Kacia Binva, Arzazi and Aron a light round steel shield with a leather arm strap and a steel tipped spear. Then hang a caged electric lamp outside the bars of the strong room, as many as you can."}, dict(turno="Afternoon"), "col manico"),
        ({"Durin": "Ask Kacia Binva in Zone D to set out at dusk a tray of roast goat, fish, fruit, seeds and a pinch of salt for the strong room. Then with your structural intuition read the deep tubes for the pale bauxite and mark the richest seam with chalk for Drogath and Gromm. Then read the muscovite pegmatite intrusion where the fluorite and molybdenite lie and mark with chalk the cassiterite, the heavy black tin stone."}, dict(turno="Afternoon", dove={"Durin": CASA}), "nessun lavoro che produce"),
        ({"Drogath": "Staying in Inside Crashed UFO, load your Gatling gun with forty rounds."}, dict(turno="Noon"), "armor piercing"),
        ({"Julia": "Using none of your alien pieces finish the carriage, then rest."}, dict(turno="Evening"), "BLOCCO SONNO"),
        ({"Iris": "x" * 496}, dict(turno="Noon"), "lungo 496"),
        ({"Iris": "Fit the cross-slide screw."}, dict(turno="Noon"), "caratteri"),
        ({"Iris": "Walk to the leather workshop carrying nothing and ask Kacia for furs."}, dict(turno="Noon"), "negazione sui pesi"),
        ({"Varrik": "Staying in Inside Crashed UFO, pack the alien stones you find."}, dict(turno="Noon"), "alien artifact, not stone"),
        ({"Nymeris": "Staying in Inside Crashed UFO, fire your Ray Gun at every alien you see."}, dict(turno="Noon"), "bare hand"),
        ({"Nymeris": "Staying in Inside Crashed UFO, fire the Ray Gun in your bare hand, which almost melts rock."}, dict(turno="Noon"), "parola che limita"),
        ({"Baldrik": "Using none of your alien pieces, show Midfinger how to bore the bearing blocks."}, dict(turno="Noon"), "Midfinger e' partito"),
        ({"Gromm": "Carry the steel to King at the gate."}, dict(turno="Noon"), "King e' partito"),
        ({"Gromm": "Carry the steel to Aron at the gate."}, dict(turno="Noon", assenti=["Aron"]), "Aron e' fuori zona"),
        ({"Durin": "Staying in Inside Crashed UFO, keep watch from cover to cover until dawn."}, dict(turno="Pre-dawn"), "al Pre-dawn non dorme"),
        ({"Nyx": "Scrape the pelts and salt them."}, dict(turno="Morning"), "dorme al Morning"),
        ({"Julia": "Using none of your alien pieces, weigh one of your Ray Guns on the scale."}, dict(turno="Noon"), "niente misure"),
        ({"Iris": "See if you can turn the spindle true."}, dict(turno="Noon"), "ordine insicuro"),
        ({"Iris": "Turn several lathe cutting tool blanks from chromium steel, then harden and temper them in the hearth."}, dict(turno="Noon"), "si tratta a caldo senza dire dove"),
        ({"Aeryth": "Take a bar of nickel chromium steel and heat it until it glows, then draw it to thin resistance wire."}, dict(turno="Noon"), "si tratta a caldo senza dire dove"),
        ({"Iris": "Chill the quench trough at the electric arc forges with one of your Frozen Embers, then wrap the Frozen Embers back in your pack and turn lathe tool blanks, as many as you can."}, dict(turno="Noon", gear={"Iris": "alien Ray Gun, Light Glass plate"}), "non e' sulla scheda"),
        ({"Aeryth": _DA_AERYTH, "Iris": "Turn lathe tool blanks from chromium steel on the new metal lathe, as many as you can."}, dict(turno="Midnight"), "Aeryth da' a Iris"),
        ({"Iris": _A_IRIS, "Aeryth": "Wire the second hotplate on the upper forge terrace, as many as you can."}, dict(turno="Midnight"), "Iris riceve da Aeryth"),
        ({"Gromm": "Before you sleep, ask Arzazi for twenty meters of thick rigging cordage. Then go to your own sleeping place and sleep until dawn."}, dict(turno="Pre-dawn"), "dorme in questo turno"),
    ]
    # note: non bloccano il batch, ma devono comparire
    note = [
        ({"Nyx": "Go east to Bright Jungle, taking first your two pelts."}, dict(turno="Evening", dove={"Nyx": "Wild Shore"}), "viaggio da solo"),
        ({"Nyx": "Go east to Dire Jungle."}, dict(turno="Evening", dove={"Nyx": "Bright Jungle"}), "forma piena"),
        ({"Nyx": "Staying in Wild Shore, fill your woven bark basket with shells for your resin tree cache."}, dict(turno="Noon", dove={"Nyx": "Wild Shore"}), "bastano poche parole"),
    ]
    falliti = 0
    for elenco, blocca in ((casi, True), (note, False)):
        for P, kw, atteso in elenco:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                esito = check(P, **kw)
            if (blocca and esito) or atteso not in buf.getvalue():
                falliti += 1
                print(f"AUTOTEST FALLITO: atteso '{atteso}' per {P}\n{buf.getvalue()}")
    buoni = {"Gromm": "With your great troll strength lift and hold every heavy piece for Baldrik, Iris and Julia at the new metal lathe on the upper forge terrace as they show you, carrying from the terrace stores the motor, the steel and the tools they ask for.",
             "Aeryth": "Staying in Inside Crashed UFO, follow Durin room by room behind Ironcrown's Aegis, hidden from every eye in the green cloud of the Mist Stone in your gloved left hand. With elven precision, hearing and night vision, reading the light and air shimmer through your Light Glass plate showing every warm heat bloom, call every alien you see to Nymeris and fire your Ray Gun that melts clean through anything in your bare right hand from the shield's edge. Wrap the Mist Stone in your pack.",
             "Nyx": "Go east to Dire Jungle, your directional sense of smell and fast reflexes keeping you clear of the swamp pools and of every danger."}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        esito = check(buoni, turno="Evening", dove={"Gromm": CASA, "Aeryth": "Inside Crashed UFO", "Nyx": "Bright Jungle"})
    if not esito:
        falliti += 1
        print("AUTOTEST FALLITO: i blocchi buoni non passano\n" + buf.getvalue())
    # un passaggio scritto bene dai due lati, con le schede: nessuna riga PASSAGGIO ne' GEAR
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        check({"Aeryth": _DA_AERYTH, "Iris": _A_IRIS}, turno="Midnight",
              gear={"Aeryth": "Frozen Ember x12, Mist Stone x2, alien Ray Gun x7, Light Glass", "Iris": "alien Ray Gun, Light Glass"})
    if "PASSAGGIO" in buf.getvalue() or "GEAR:" in buf.getvalue():
        falliti += 1
        print("AUTOTEST FALLITO: il passaggio scritto bene viene segnalato\n" + buf.getvalue())
    print("AUTOTEST OK: " + str(len(casi) + len(note) + 2) + " casi" if not falliti else f"AUTOTEST: {falliti} casi falliti, lo script non e' affidabile")
    return not falliti


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: autotest()
    elif a[0] == "ora": print(adesso())
    elif a[0] == "orari": [controlla_orari(f) for f in a[1:]]
    elif a[0] == "confronta": confronta(*a[1:])
```
