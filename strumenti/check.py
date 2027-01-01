"""Controllo dei prompt di Avasta (dai documenti 09c, parte 1, e 09c2, parte 2, con le aggiunte di 09e e 09f; rifatto il 22 dicembre 2026).
    python3 check.py                                   # autotest: deve dire AUTOTEST OK
A ogni batch (i testi stanno in un file json, unica fonte dei testi):
    from check import check, stampa
    check(P, turno='Evening', dove={...}, sonno={...}, gear={...})   # P = {personaggio: testo}; dove = {personaggio: zona}; gear = voci delle schede
    print(stampa(P, 'Evening', casella=1))                           # blocchi pronti da consegnare, nell'ordine dell'app
Orari dei documenti: adesso() da' l'ora dell'orologio; controlla_orari(file) segnala gli orari nel futuro.
La lista di controllo completa e' il documento 02a: lo script ne vede solo una parte (non vede il mondo).
"""
import re, sys, io, datetime, contextlib
try:
    from zoneinfo import ZoneInfo
    _TZ = ZoneInfo("Europe/Dublin")
except Exception:
    _TZ = datetime.timezone.utc

# ---------- questa partita (da cambiare in una partita nuova) ----------
ORDINE = ["Vera", "Nyx", "Iris", "Julia", "Varrik", "Aeryth", "Drogath", "Nymeris", "Gromm", "Baldrik", "Durin"]  # ordine dell'app (9-10 dic; Vera prima dal 13 dic, 09:33)
NOMI = {"Vera": "Vera Corvino", "Nyx": "Nyx", "Iris": "Iris Moonveil", "Julia": "Julia Morrowind", "Varrik": "Varrik Deepvein", "Aeryth": "Aeryth Moonveil",
        "Drogath": "Drogath", "Nymeris": "Nymeris Moonveil", "Gromm": "Gromm", "Baldrik": "Baldrik Runeforg", "Durin": "Durin Ironcrown"}
NOSTRI = list(ORDINE)
ABITANTI = ["Kacia", "Arzazi", "Aron", "Lollino", "Reptile", "Fabbro"]  # Lollino a deleghe (14 dic 23:35); King e Krystil morti (15 dic 14:36); Reptile (17 dic) e Fabbro come abitanti
ASSENTI = ["Reptile"]  # partito il 23 dicembre, da verificare a ogni turno
PARTITI = ["Bobo", "Labrador", "Midfinger", "King", "Krystil"]  # partiti, morti o da ignorare: mai nei blocchi (02d 24)
# Alleato autonomo. La posizione si verifica per il turno, senza delega obbligatoria.
GUNDREN = r"(?i:\b(?:Gundren(?: Ironskin)?|Ironskin)\b)"
ESECUTORI = ["Gromm", "Drogath"]                    # intelligenza bassa: troll, orchi
ELFI = ["Iris", "Aeryth", "Nymeris"]   # vedono gia' al buio: per loro la Light Glass porta solo il calore (11 dic, 14:57)
NANI = ["Varrik", "Baldrik", "Durin"]               # intuito strutturale: leggere, tagliare, costruire, la pietra
UMANI = ["Vera", "Julia"]                           # "Fast learner": quando impara o insegna
CATFOLK = ["Nyx"]                                   # "Directional sense of smell", "Fast reflexes", "Night vision"
# 15 dic, 14:20 (Davide): una Light Glass a testa a tutti i nostri non troll. Niente ai troll, agli abitanti, ai personaggi di altri giocatori.
LIGHT_GLASS = [n for n in ORDINE if n not in ESECUTORI]
# Doti di razza, con le parole della scheda (02a parte D). Per ogni razza: (quando serve, parola da trovare, che cosa scrivere)
# Dal 27 dic 2026 (Davide, 00:10) e' solo un riferimento per chi scrive: l'avviso automatico e' tolto, le doti si scrivono quando servono.
DOTI = {
    "troll":   [(r"\b(lift|lifts|lifting|carry|carries|carrying|haul|hauls|hauling|hold|holds|holding|force|forces|break|breaks|breaking|swing|swings|pull|pulls|drag|drags)\b", r"troll strength", "with your great troll strength")],
    "nano":    [(r"\b(read|reads|reading|build|builds|building|cut|cuts|cutting|bore|bores|boring|mine|mines|mining|vein|veins|seam|seams|wall|walls|rock|stone)\b", r"structural intuition", "with your structural intuition")],
    "elfo":    [(r"\b(fire|fires|firing|aim|aims|aiming|shoot|shoots|shot)\b", r"precision", "with elven precision"),
                 (r"\b(watch|guard|dark|night|tunnel|shaft)\b", r"night vision", "and night vision"),
                 (r"\b(listen|listens|listening|hiss|leak|leaks|hear|hears|hearing)\b", r"hearing", "with elven hearing")],
    "catfolk": [(r"\b(track|tracks|smell|smells|hunt|hunts|snare|snares|danger|travel|scout|scouts)\b", r"sense of smell", "with your directional sense of smell"),
                 (r"\b(watch|guard|dark|night)\b", r"night vision", "and night vision"),
                 (r"\b(fire|fires|firing|dodge|spring|leap|leaps)\b", r"fast reflexes", "and fast reflexes")],
    "umano":   [(r"\b(learn|learns|learning|teach|teaches|teaching|study|studies|studying|record|records|recording|write|writes|writing)\b", r"fast learner", "as a fast learner")],
}
# regola fissa (11 dic, 00:48): i catfolk dormono al Morning e lavorano al Pre-dawn
SONNO_DI = {n: "Morning" for n in CATFOLK}
PEZZI_ALIENI = []                                   # regola ritirata il 15 dic alle 20:45 (Davide)
CASA = "Volcanic Mouth"
PRODUCE = r"\b(distilling|harvesting|varnishing|assembling|dissolving|collecting|sharpening|dissolved|gathering|assembles|distiling|quenching|hammering|soldering|dissolves|annealing|varnishes|tempering|distilled|harvested|collected|varnished|repairing|chiseling|polishing|quarrying|sharpened|assembled|stitching|planting|pressing|quarries|sharpens|crafting|distiled|collects|training|twisting|teaching|spinning|harvests|dissolve|carrying|annealed|assemble|quenched|chiseled|polished|stitches|braiding|stacking|mounting|gathered|grinding|smelting|polishes|building|stitched|bottling|quarried|quenches|tempered|crushing|drilling|repaired|riveting|soldered|hammered|distills|distils|harvest|winding|hanging|bottled|shaping|pouring|turning|salting|lapping|glazing|gathers|hammers|rolling|planted|casting|trained|cutting|mounted|teaches|bolting|builded|growing|carried|anneals|twisted|smelted|hunting|crushes|stacked|cooking|carving|collect|teached|packing|hauling|melting|boiling|varnish|crushed|spinned|weaving|sharpen|tanning|milling|braided|smoking|riveted|fitting|forging|solders|running|carries|grinded|drilled|drawing|bottles|brewing|sorting|tempers|distill|carting|welding|repairs|fishing|presses|pressed|chisels|crafted|raising|loading|mending|digging|glazed|rolled|curing|fitted|cutted|raised|twists|sawing|fished|boiled|solder|raises|glazes|shaped|drills|lapped|rivets|drawed|smoked|firing|distil|hauled|sorted|crafts|ground|mended|mining|braids|taught|welded|polish|carved|stitch|digged|forges|brewed|casted|gather|repair|hammer|laying|chisel|builds|making|loaded|winded|cooked|weaves|forged|wiring|grinds|turned|hunted|filing|drying|bottle|carted|tanned|weaved|melted|bolted|carves|poured|smokes|milled|quarry|mixing|packed|temper|trains|plants|salted|growed|mounts|smelts|towing|stacks|hanged|fishes|runned|sewing|baking|quench|anneal|shapes|cures|casts|dries|fired|packs|filed|press|braid|cured|grind|pours|bolts|cooks|makes|twist|baked|wired|hangs|mixed|glaze|hunts|files|carts|towed|smelt|mixes|tying|forge|winds|layed|mends|drill|sewed|maked|build|rolls|built|train|teach|welds|plant|salts|drawn|fires|sawed|wound|crush|rivet|grows|carve|mount|weave|dried|boils|raise|mines|loads|brews|carry|wires|hauls|shape|mills|stack|smoke|sorts|turns|mined|draws|melts|craft|spins|bakes|melt|cook|drew|mend|wire|grow|fits|fish|hang|hunt|wind|tans|bolt|sewn|laid|lays|spin|load|fire|sawn|bake|haul|boil|mill|cast|draw|brew|make|cuts|cart|spun|mine|laps|saws|made|tows|runs|ties|hung|sews|sort|pack|weld|pour|tied|file|cure|digs|roll|salt|turn|sew|dig|ran|tan|lay|mix|lap|saw|run|fit|cut|tie|dug|dry|fed|tow)\b"
TURNI = ("Pre-dawn", "Morning", "Noon", "Afternoon", "Evening", "Midnight")
MARGINE = 495  # massimo del sito 500, tenere 5 caratteri liberi
ZONE_NOMI = ("Inside Crashed UFO|Overlook Plateau|UFO Crash Site|Cliffs Foot|Volcanic Mouth|Dire Jungle|Bright Jungle|Wild Shore|"
             "Rocky Shore|Volcanic Foothills|Splintered Peaks|Salt Lake|Deep Forest|Central Marsh|Warm Waters|Dual Peak Island")
ZONE = r"(the )?(" + ZONE_NOMI + r")\b"
# confini noti (documento 01): (da, a) -> direzione; il contrario si ricava da solo
_CONFINI = {("Wild Shore", "Bright Jungle"): "east", ("Bright Jungle", "Dire Jungle"): "east", ("Dire Jungle", "Volcanic Mouth"): "east",
            ("Volcanic Mouth", "Cliffs Foot"): "north", ("Cliffs Foot", "UFO Crash Site"): "north", ("UFO Crash Site", "Overlook Plateau"): "north",
            ("Volcanic Foothills", "Volcanic Mouth"): "north", ("Volcanic Mouth", "Splintered Peaks"): "northwest",
            ("Cliffs Foot", "Splintered Peaks"): "west", ("Splintered Peaks", "Salt Lake"): "west", ("Dire Jungle", "Splintered Peaks"): "north",
            ("Bright Jungle", "Salt Lake"): "north", ("Wild Shore", "Rocky Shore"): "west", ("Wild Shore", "Deep Forest"): "north",
            ("Dire Jungle", "Salt Lake"): "north"}  # Dire Jungle-Salt Lake: detto da Davide dalla mappa il 12 dic alle 20:15, mai percorso
_OPPOSTO = {"north": "south", "south": "north", "east": "west", "west": "east", "northwest": "southeast", "southeast": "northwest",
            "northeast": "southwest", "southwest": "northeast"}
VICINE = dict(_CONFINI)
VICINE.update({(b, a): _OPPOSTO[d] for (a, b), d in _CONFINI.items()})
# attenzione ai pericoli fuori casa (11 dic, 12:02; 02e 28 e 30)
ZONE_CORTE = ["Volcanic Mouth", "Cliffs Foot", "Overlook Plateau", "Wild Shore", "Bright Jungle"]
ATTENTI = (r"\b(dangers?|unseen|ambush|alert|senses?|smell|nose|hearing|night vision|heat bloom|shields?|cover|watch|hidden|"
           r"clear of|wide of|caution|carefully)\b")
# raccolte e lavori che costano tempo: mai dentro la frase del viaggio (2-3 dic; 02e 29)
LAVORO_IN_VIAGGIO = (r"\b(gather\w*|collect\w*|pick(ing)? up|hunt\w*|dig(ging)?|fill(ing)?|search\w*|look(ing)? for|forag\w*|harvest\w*|"
                     r"set(ting)? (your |the )?snares?|skin(ning)?|scrap\w*|fish(ing)?)\b")
LABEL_OK = ["eastern slope", "eastern slopes", "southern rim", "eastern steam vent", "upper forge terrace", "eastern foundry pit",
            "eastern brick kiln",
            "Western Overhang Forward Camp", "western hull", "east wall",
            "West radial corridor", "North radial corridor", "East radial corridor", "South radial corridor"]
NPC = rf"\b(Kacia|Aron|Krystil|Arzazi|Lollino|King|Midfinger|Reptile|Fabbro|Calla)\b|{GUNDREN}"  # Calla: ospite, il suo Ray Gun l'ha gia' avuto (31 dic)
ALIENO = r"\b(Ray Guns?|alien weapons?|artifacts?|floating plates?|Untrue Mirror|Light Glass|Talking Stone|power cells?|alien devices?|whole devices?)\b"
NUMERI = "one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve"
PLURALI_ARTEFATTI = (r"\b((?:Repel|Boiling|Mist|Talking|Place Memory|Jumping|Perturbing|Observed|Shrieking|Light|Repeated Motion) Stones|"
                     r"Frozen Embers|Repelling Twins|Soft Metal Sheets|Delayed Metal Sheets|Heavy Pebbles|Wind Spheres|Bent Space Lenses)\b")
# artefatti che si usano fuori dallo zaino e ci devono tornare nello stesso blocco (02d 22 e 24); Light Glass e Ray Gun si portano addosso
RITORNO = (r"\b(Mist Stones?|Repel Stones?|Repeated Motion Stones?|Soft Metal Sheets?|Boiling Stones?|Bent Space Lens|Wind Spheres?|Untrue Mirror|"
           r"Talking Stones?|Place Memory Stones?|Jumping Stones?|Perturbing Stones?|Observed Stones?|Shrieking Stones?|Light Stones|Frozen Embers|"
           r"Three Sided Plate|Thirty Six Sided Cube|Heavy Pebbles|Delayed Metal [Ss]heets?|Repelling Twins|Slow Falling Dust|power cells?)\b")
# 16 dic, 20:33 (Davide; obiettivo 3 di 25; 02a 13, impianti fissi): un artefatto puo' restare montato in un impianto di casa che ha un nome suo.
IMPIANTI = []
# frase d'effetto di ogni artefatto usato (11 dic, 10:16-10:33): segno che deve esserci, frase lunga / corta (tabella in 13b)
CALORE_LENTE = r"heat bloom|orange glow|warm or cold|\bheat\b|\bwarm\w*|hot spots?|hot plumes?|hot swelling|runs? hot|running hot|cools? unevenly|raw sores?"
EFFETTI = {
 r"Mist Stone": (r"\bhid(e|es|ing|den)\b", "whose freezing green cloud hides your shape and heat from every eye / hidden from every eye in its green cloud"),
 r"Repel Stones?": (r"blast doors|gliding above the ground|hovering", "which held massive blast doors hovering / nel Brak basta la forma piena: 'that four Repel Stones hold gliding above the ground' (02a F)"),
 r"Repeated Motion Stones?": (r"on its own", "which after one push drives itself forward again and again on its own / that moves again on its own"),
 r"Soft Metal Sheets?": (r"dead soft lead", "folding like dead soft lead and deadening every blow / that folds like dead soft lead"),
 r"Boiling Stones?": (r"steam", "where one drop of water bursts into high pressure steam / that burst water into steam"),
 r"Bent Space Lens": (r"corner", "bending the light to show you clearly around any blind corner / that sees around corners"),
 r"Wind Sphere": (r"\b(draw|draws|drawing|pull|pulls|pulling)\b", "drawing dust and mist to it in a quiet draft / that draws in mist"),
 r"power cells?": (r"dynamo", "whose energy is far beyond any galvanic or dynamo output / beyond any dynamo"),
}
# oggetti che devono stare sulla scheda di chi li usa (15 dic, 20:59): nomi senza la s del plurale, come li scrive il Gear
OGGETTI_GEAR = ["Mist Stone", "Repel Stone", "Repeated Motion Stone", "Soft Metal Sheet", "Boiling Stone", "Bent Space Lens", "Wind Sphere",
                "Untrue Mirror", "Talking Stone", "Place Memory Stone", "Jumping Stone", "Perturbing Stone", "Observed Stone", "Shrieking Stone",
                "Light Stone", "Frozen Ember", "Three Sided Plate", "Thirty Six Sided Cube", "Heavy Pebble", "Delayed Metal Sheet",
                "Repelling Twin", "Slow Falling Dust", "Ray Gun", "Light Glass", "Ironcrown's Aegis", "Kingsbane", "Shadowveil cloak",
                "Alien Language Handbook", "Alien Sound Handbook", "Alien Phrase Handbook", "Alien Cube Handbook"]
GEAR_RE = r"\b(" + "|".join(re.escape(x) for x in OGGETTI_GEAR) + r")s?\b"
DAI = r"\b([Gg]ive|[Gg]ives|[Gg]iving) "
DIREZ = r"(north|south|east|west|northeast|northwest|southeast|southwest)"
VIAGGIO = r"\b(go|goes|walk|ride) " + DIREZ + r" to " + ZONE
COSTRUISCE = (r"\b(build|building|make|making|forge|forging|fit|fitting|assemble|assembling|mount|mounting|cast|casting|bore|boring|"
              r"wind|winding|mill|milling|grind|grinding|rivet|riveting|weld|welding)\b")
LINT = [
 (r"\b(rest|rests|resting|sleep|sleeps|sleeping|nap|to bed|night off)\b", "riposo o sonno fuori dal Pre-dawn: serve un lavoro vero", "nonpredawn"),
 (r"\bask \w+ the way\b", "strada chiesta invece che scritta", None),
 (r"\bhow many hours\b|\bhow long\b", "richiesta di tempi", None),
 (r"\b(north|south|east|west|northeast|northwest|southeast|southwest)(ward|wards|ern)?\b", "parola di direzione (rischio cambio di zona)", "direction"),
 (r"\bit is yours\b|\bis yours\b", "pronome ambiguo in un discorso riportato", None),
 (r"\b(notes?|logbook|write down|draw|sketch a)\b", "appunti o disegni", None),
 # Davide, 28 dicembre 2026: la manutenzione serve a far nominare le macchine, non a trovare difetti
 (r"\bAron\b[^.]*\b(how (it|they|each|the [^.]*?) stands?\b|what (it|they|each|each one) needs?\b|what he (found|finds|saw)\b|no repairs?\b|inspect\w*)",
  "manutenzione di Aron: niente domande sullo stato ne' parole di guasto, solo 'service' e l'elenco di quelle fatte (28 dic)", None),
 (r"\bgo (down|up|back)? ?(to|into) the (crater|basin)\b|\bbasin floor\b", "meta fuori zona: aggiungere staying in ...", None),
 (r"\bmy (king|lord|queen|brother)\b|\bbig brother\b", "voce che parla: niente appellativi (02c 16)", None),
 (r"\breport anything unusual\b|\bwake \w+ if\b|\bkeep the lookout\b|\bwarn(ing)? \w+ of any\b", "frase senza effetto visibile: vincolo generico (02c 16)", None),
 (r"\bequip yourself\b", "equip di routine: il Gear si aggiorna da solo il turno dopo (02c 16)", None),
 (r"\b(try to|tries to|trying to|see if|if you can|attempt to|if possible)\b", "ordine insicuro ('vedi se riesci'): scrivere la cosa da fare con cio' che c'e'", None),
 (r"\bcharcoal (pits?|kilns?|burn\w*)\b|\bmake charcoal\b|\bburn (the )?wood\b", "carbone di legna: fosse aperte l'ultima volta la sera del 7 (02c 20)", None),
 # aggiunte dell'11 dicembre (giorno)
 (r"\b(almost|nearly|barely|hardly)\b", "parola che limita un effetto ('almost e' una limitazione', 8 dic): scrivere solo cio' che abbiamo visto", None),
 (r"\brecharg\w*|\bout of charge\b|\bcharges? left\b|\bpre ?charged\b|\bruns? out\b", "limite del narratore (carica, ricarica): mai nei prompt (02c 19)", None),
 (r"\b(dead|broken|faulty|spent|useless|jammed) (Ray Guns?|guns?|alien weapons?)\b|\b(gun|Gun) that (does|did|will) not (fire|work)\b|\bif it fires\b"
  r"|\bsee which (work|fire)\b|\btry again\b|\bwhat wakes it\b", "Ray Gun trattato come guasto: e' sempre un'arma che spara (02c 18)", None),
 (r"\bhow many (shots|charges)\b", "mai chiedere quanti colpi tiene un Ray Gun (02c 18)", None),
 (r"\bcarry(ing)? (nothing|no loads?|no weight)\b", "negazione sui pesi: fa lasciare tutto il Gear; scrivere chi porta, col nome (02d 22)", None),
 (r"\balien stones?\b|\bevery stone\b|\bthe stones\b", "'alien artifact, not stone' per le cose da trovare e prendere (02d 23)", None),
 (r"\bemitter bars?\b|\balien bars?\b", "mai 'bars': 'alien weapons' o 'Ray Gun' (02c 18)", None),
 (r"\b(discord|narrator|players?|prompts?|credits?)\b", "parola da fuori gioco: nei prompt solo azioni di gioco e nomi di personaggi", None),
 # Partenza confermata da Davide. I vecchi nomi della stanza e degli oggetti restano validi.
 (r"\b(?:Roger|Drone ?43)\b(?!'s (?:old |former )?(?:strong room|room|workbench|bench|charging station|lessons?|handbook|message|Ray Gun)\b)",
  "Roger è assente, non assegnargli lavori né contare sulla sua presenza (fonti/04.md, «Roger è assente»)", None),
 (r"\b(on|along) (the|your) way\b|\bas you (go|travel|walk|pass)\b|\balong the road\b|\ben route\b|\bwhile (traveling|travelling|walking)\b",
  "raccolte o lavori lungo la strada: finiscono prima del cammino e il tempo non basta per il confine (2-3 dic). Prima fai qui, poi vai (02e 29)", None),
]


# «if it is already finished, go straight on to…»: la frase di ripiego, per un pezzo che la cronaca lascia in dubbio
RIPIEGO = r"\bif (?:it|they|this|that|[a-z' ]{1,40}?) (?:is|are) already (?:finished|done|built|made|completed?)\b"


def _frasi(t):
    return [x for x in re.split(r'(?<=[.!?])\s+', t.replace("L.U.N.A.", "LUNA").strip()) if x]


def espandi(P):
    """Una voce per destinatario anche se il testo di viaggio è comune."""
    if not isinstance(P, dict):
        raise ValueError("attesa una mappa di blocchi")
    per_nome = {}
    for gruppo, testo in P.items():
        nomi = re.split(r"[+ ,/]+", gruppo.strip()) if isinstance(gruppo, str) else []
        if not nomi or not isinstance(testo, str) or not re.search("[A-Za-z]", testo):
            raise ValueError(f"blocco vuoto o non valido per {gruppo}")
        for nome in nomi:
            if nome not in ORDINE or nome in per_nome:
                raise ValueError(f"nome sconosciuto o ripetuto: {nome}")
            per_nome[nome] = testo
    mancanti = [n for n in ORDINE if n not in per_nome]
    if mancanti:
        raise ValueError("PERSONAGGI senza blocco: " + ", ".join(mancanti))
    return {n: per_nome[n] for n in ORDINE}


def _schede(dove, gear):
    if not isinstance(dove, dict) or not isinstance(gear, dict):
        raise ValueError("posizioni e Gear obbligatori")
    normalizzato = {}
    for n in ORDINE:
        zona, voci = dove.get(n), gear.get(n)
        if not isinstance(zona, str) or not zona.strip():
            raise ValueError(f"posizione mancante per {n}")
        if isinstance(voci, list) and all(isinstance(v, str) and v.strip() for v in voci):
            normalizzato[n] = "\n".join(voci)  # [] solo per un Gear verificato vuoto
        elif isinstance(voci, str) and voci.strip():
            normalizzato[n] = voci
        else:
            raise ValueError(f"Gear mancante o illeggibile per {n}")
    return normalizzato


def check(P, turno="", sonno=None, dove=None, assenti=None, gear=None, dormono=None):
    """Controllo completo e bloccante. La verifica manuale del file 04 resta necessaria."""
    try:
        testi = espandi(P)
        if turno not in TURNI:
            raise ValueError(f"turno non riconosciuto: {turno}")
        gear = _schede(dove, gear)
        assenti = ASSENTI if assenti is None else assenti
        if dormono is None:
            dormono = list(ABITANTI) if turno == "Pre-dawn" else []
        for gruppo, ammessi in ((assenti, ABITANTI + ["Gundren"]), (dormono, ABITANTI)):
            if not isinstance(gruppo, (list, tuple, set)) or any(n not in ammessi for n in gruppo):
                raise ValueError("nomi assenti o a riposo non validi")
        if sonno is not None and (not isinstance(sonno, dict) or any(
                n not in testi or not isinstance(m, str) or not m.strip() for n, m in sonno.items())):
            raise ValueError("indicare le eccezioni al sonno per singolo personaggio con il motivo")
    except ValueError as ex:
        print("DA RIVEDERE:", ex)
        return False

    ok = _controlla_testi(testi, turno, sonno, dove, assenti, gear, dormono)
    insieme = " ".join(testi.values())
    senza = [n for n in ABITANTI if n not in assenti and n not in dormono
             and not re.search(r"\b" + re.escape(n) + r"\b", insieme)]
    if senza:
        print("DELEGHE mancanti:", ", ".join(senza))
        ok = False
    else:
        print("DELEGHE: verificare a mano incarico, presenza e luogo per ogni abitante sveglio.")
    print("TUTTO OK" if ok else "DA RIVEDERE: non salvare gli ordini.")
    return ok


def _controlla_testi(P, turno="", sonno=None, dove=None, assenti=None, gear=None, dormono=None):
    """sonno = {personaggio: motivo} per le sole eccezioni al sonno GIA' DETTE A DAVIDE.
    dove = {personaggio: zona} dal controllo del mondo. assenti = abitanti fuori zona e Gundren se assente.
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
        if len(t) > MARGINE: probs.append(f"lungo {len(t)}")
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
            # 27 dic, 02:46 (Davide: "E' un nerf"): dal Pre-dawn del 27 la lente rende chiaro il buio e non mostra piu' il calore
            if any(re.search(r"Light Glass", f) and re.search(CALORE_LENTE, f, re.I) for f in fr):
                probs.append("REGOLA: Light Glass nerfato: non mostra piu' il calore, solo vista al buio; usare doti di razza e abilita' (Davide, 27 dic, 02:46)")
            if any(n in ELFI for n in nomi_k) and re.search(r"\b(making|make|makes|turning|turns) (the )?dark\w* (\w+ )?(bright|glow)|dark (areas|spaces|rooms?) (appear|look|glow)", t, re.I):
                probs.append("REGOLA: Light Glass che rende chiaro il buio a un'elfa: doppia la vista notturna; dopo il nerf del 27 dic alle elfe la lente non da' niente (Davide, 11 dic, 14:57)")
        # 30 dic, 11:10 (Davide): il narratore usa tutto cio' che c'e' nello zaino; il numero si scrive sempre e si comincia da uno
        for _pl in sorted(set(re.findall(PLURALI_ARTEFATTI, t))):
            if _pl == "Repel Stones" and re.search(r"\bBrak\b", t):
                continue
            if not re.search(rf"\b({NUMERI})\b( single| pairs?)?( of (your|the|his|her))?( alien| artifact){{0,2}} {_pl}\b", t, re.I):
                probs.append(f"REGOLA: {_pl} senza il numero: il narratore usa tutto cio' che c'e' nello zaino. Scrivere quanti, cominciando da 'one' (Davide, 30 dic, 11:10)")
        m = re.search(RITORNO, t)
        if m and re.search(r"\bthe Brak\b", t) and m.group(0).startswith("Repel"):
            m = None          # 02a F: le quattro pietre restano nelle tasche degli angoli del Brak
        if m and m.group(0).startswith("Mist") and re.search(r"\blocket\b", t, re.I) and re.search(r"\bshut\b", t, re.I):
            m = None          # 17 dic, 03:28: la Mist Stone di Nyx sta nel suo ciondolo ("chest locket"): chiuderlo e' il ritorno (Davide, 03:12-03:25)
        _impianto = False
        if m:
            _con = [_f for _f in fr if re.search(RITORNO, _f)]
            _fisso = lambda _f: bool(re.search(r"\bfixed in place\b", _f, re.I)) or any(_i.lower() in _f.lower() for _i in IMPIANTI)
            if _con and any(_fisso(_f) for _f in _con):
                _impianto = True
                if all(_fisso(_f) for _f in _con):
                    m = None      # 02a 13, impianti fissi: tutte le frasi con l'artefatto lo lasciano montato
        if m and not re.search(r"\bpacks?\b", t, re.I):
            probs.append(f"REGOLA: {m.group(0)} usato fuori dallo zaino: deve tornarci nello stesso blocco, col nome intero (02d 22 e 24)")
        if m and re.search(r"\b(the|your|her|his|its) (lens|sphere|mirror|cube|stones?|sheet|plate)\b", t):
            probs.append("REGOLA: nome intero dell'artefatto, mai 'the lens' o 'the stone' (02d 24)")
        if re.search(r"\bRay Guns?\b", t) and re.search(r"\b(fire|fires|firing|shoot|shoots|shooting|shot|shots)\b", t, re.I) and not re.search(r"\bbare\b", t, re.I):
            probs.append("REGOLA: Ray Gun che spara senza 'in your bare hand' (direttiva; 13b, 8 dic)")
        # 1 gen, 15:43 (Davide, sui troll che giravano l'argano a mano: «Se c é uno strumento, va usato.»)
        if any(re.search(r"\bcapstan winch\b", x) and not re.search(r"\bmotorized (geared )?capstan winch\b|\bservic", x, re.I) for x in fr):
            probs.append("REGOLA: argano senza 'motorized': i troll lo girano a mano. 'the motorized capstan winch' (Davide, 1 gen)")
        for x in fr:
            if (re.search(RITORNO, x) or re.search(r"\bRay Guns?\b|\bLight Glass\b|\balien\b", x)) and re.search(r"\b(measur\w*|weigh\w*|galvanometer)\b", x, re.I):
                probs.append("REGOLA: niente misure degli artefatti: farne descrivere natura e funzionamento (02d 26)")
            if re.search(NPC, x) and re.search(ALIENO, x, re.I):
                probs.append(f"REGOLA: abitante e oggetto alieno nella stessa frase: gli oggetti alieni solo ai nostri (02c 20) ('{re.search(NPC, x).group(0)}')")
            if re.search(ALIENO, x, re.I) and re.search(r"\b(chest(?! locket)|crate|(?<!basalt )shelf|sack|box)\b", x, re.I) and not re.search(r"\bpacks?\b", x, re.I):
                probs.append("REGOLA: oggetto alieno e contenitore senza 'pack': il bottino va nello zaino (02c 19-20)")
        # 15 dic, 18:50 (Davide: "smettiamo di dire 'senza utilizzare gli artefatti alieni' di continuo"): PEZZI_ALIENI e' vuota
        _sostituibile = re.search(r"\b(motors?|cells?|control units?|sensors?|relays?|pumps?|batter\w+|circuit\w*|dynamos?)\b", t, re.I)
        if _sostituibile and re.search(r"\b(a new|your own|[A-Z][\w']*'s (first|second|third|fourth|fifth|sixth|seventh|eighth|ninth|tenth)) [\w ]{0,20}(motor|cell|unit|pump|dynamo)", t):
            _sostituibile = None
        if any(n in PEZZI_ALIENI for n in nomi_k) and _sostituibile and re.search(COSTRUISCE, t, re.I) and not re.search(r"keeping (your alien pieces in your pack|them packed there)|using none of your alien pieces", t, re.I) \
                and not re.search(RITORNO, t) and not re.search(r"\bRay Guns?\b", t):
            probs.append("REGOLA: costruisce con pezzi alieni unici nello zaino: manca 'keeping your alien pieces in your pack' (02d 22)")
        if any(e in nomi_k for e in ESECUTORI) and re.search(r"\b(scorpions?|snakes?|spiders?|venom\w*)\b", t, re.I):
            probs.append("REGOLA: esecutore e animale velenoso: niente cattura di animali vivi, niente lavoro di fino o pericoloso (02c 20)")
        for p in PARTITI:
            pat = r"\bKing\b(?! Durin)" if p == "King" else r"\b" + p + r"\b"  # "King Durin" e' il titolo di Durin, non l'orco King (19 dic)
            if not re.search(pat, t): continue
            probs.append(f"REGOLA: {p} e' partito o da ignorare: niente deleghe ne' blocchi per lui (02d 24)")
        for a in assenti:
            pat = GUNDREN if a == "Gundren" else r"\b" + re.escape(a) + r"\b"
            if re.search(pat, t): probs.append(f"REGOLA: {a} e' fuori zona: nessuna delega possibile finche' non torna")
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
        if re.search(GUNDREN, t) and "Gundren" not in assenti:
            nota += " | NOTA: Gundren Ironskin, alleato autonomo. Verificare presenza e incarico concordato con Davide. Nessuna casella sua o delega da abitante."
        if _impianto:
            nota += " | NOTA: IMPIANTO: artefatto lasciato fisso (02a 13, 16 dic 20:33): l'impianto ha un nome suo nel blocco, lo monta uno dei nostri, e dopo il turno si guarda il resoconto e si segna in 13b e 12"
        # 1) ogni oggetto ordinato come suo sta sulla scheda di chi lo usa: gear = {personaggio: testo del Gear letto dal sito (20)}
        if gear is not None:
            for _n in nomi_k:
                _g = gear.get(_n)
                if _g is None:
                    nota += f" | NOTA: GEAR: manca la scheda di {_n} in gear={{}}"
                    continue
                _gl, _gia = _g.lower().replace("-", " "), set()  # la scheda scrive Thirty-Six-Sided Cube, il prompt senza trattini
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
        _tb = re.sub(r"\bBrak II\b", "", t)   # il Brak II e' il secondo carretto, di Drogath: nome suo (20 dic)
        if re.search(r"\bBrak\b", _tb) and not re.search(r"\bBrak, your hovering cart\b", _tb):
            probs.append("REGOLA: the Brak senza la sua proprieta': 'the Brak, your hovering cart' (02a F; 15 dic 10:12)")
        # 30 dic, 15:23 (Davide): il Volt e' smontato e non esiste piu'. «volt» minuscolo e' l'unita' di misura e passa
        if re.search(r"\b(?:Volt|VOLT)\b", t):
            probs.append("REGOLA: il Volt non esiste piu': si nomina il pezzo, col nome della scheda (Davide, 30 dic 15:23)")
        # 16 dic, 19:12 (Davide: sapere quale forma dell'ordine usare e quando, come per le doti di razza): 02a, 'forme dell'ordine'
        if not tn.startswith("pre"):
            _ORA = r"\buntil (dawn|noon|dusk|nightfall|four|the shift ends|the end of the shift)\b"
            for _f in fr:
                _fl = re.sub(_ORA, " ", _f.lower())
                if re.search(r"\buntil\b", _fl) and re.search(r"\b(kiln|dry|dries|dried|drying|cool|cools|cooled|cooling|cold|cure|cures|cured|curing|ferment\w*|tanned|tanning|soak\w*|hardens?|sets? hard)\b", _fl):
                    nota += " | NOTA: FORMA: 'until' su una cosa coi suoi tempi (cottura, asciugatura, getto, coltura, concia): meglio il controllo per primo, 'if it is ready ..., otherwise ...' (02a, forme dell'ordine)"
                    break
            if re.search(r"\bat least\b", low):
                nota += " | NOTA: FORMA: 'at least N' solo per un minimo vero; per il massimo 'as many as you can' (02a, forme dell'ordine)"
            if (re.search(r"\b((?<!proof )test|tests|prove|proves|teach|teaches|learn from|show \w+ how|switch (it )?on|start (it )?up|drives?(?! (belt|shaft|wheel|pulley|gear|chain|train)))\b", low)
                    and not re.search(r"\buntil\b", re.sub(_ORA, " ", low))):
                nota += " | NOTA: FORMA: prova, lezione o prima accensione senza un traguardo: 'until [cio' che si vede]' (02a, forme dell'ordine)"
        # 15 dic (Iris e Lollino hanno acceso il carbone con 'forge hearth' nel blocco): direttiva del 7 dic
        if re.search(r"\bforge hearth\b|\bcharcoal\b|\bseasoned logs\b", t, re.I) and not re.search(r"\b(kiln|ash|cooling|anneal)\w*\b", t, re.I):
            probs.append("REGOLA: fuoco a legna o carbone: scrivere 'at the electric arc forges' (02a F, direttiva del 7 dic; 15 dic: Iris e Lollino hanno acceso il carbone)")
        # 15 dic, Noon e Afternoon: dove si scalda va nominato, tempra, rinvenimento e ricottura compresi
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
            probs.append("REGOLA: frase vecchia del Ray Gun. Dal 15 dicembre e' 'that melts clean through anything', o 'that melts anything a valley away' per uno sparo lungo (Davide, 15 dic 13:55) (13b)")
        # 30 dic, 21:59 (Davide, sulla vasca di Gromm scavata col piccone: «Perché non ha usato il raggio laser?»)
        if (not re.search(r"\bRay Guns?\b", t) and re.search(r"\b(pick|dig|digs|hew|hews|quarry|mine|carve|tunnel)\b", t, re.I)
                and re.search(r"\b(basalt|bedrock|rock|stone|vein|seam|floor)\b", t, re.I)
                and not re.search(r"\b(copper|malachite)\b", t, re.I)):      # rame senza Ray Gun (Davide, 1 gen, 15:46)
            nota += " | NOTA: SCAVO: roccia da scavare senza Ray Gun: prima uno solo, 'your one alien Ray Gun, that melts clean through anything', poi il piccone (04, 16 dic; Davide, 30 dic)"
        if re.search(r"\bRay Guns?\b", t) and not re.search(r"that melts|crater|punches", t, re.I) and len(t) <= 465:
            nota += " | NOTA: c'e' spazio per l'effetto del Ray Gun: 'that melts clean through anything', o 'that melts anything a valley away' se lo sparo e' lungo (13b, 15 dic)"
        if re.search(r"Light Glass", t) and not re.search(r"\buse (your|the) Light Glass plate( in your goggles)? to (see|find|look)", t, re.I):
            nota += " | NOTA: la Light Glass si ordina con verbo e scopo, 'Use your Light Glass plate to see...' (Davide, 11 dic, 15:00)"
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
    # Davide, 28 dicembre 2026, 18:37: la frase di ripiego va bene, purché non la si usi di continuo.
    ripieghi = [k for k, t in P.items() if re.search(RIPIEGO, t, re.I)]
    if len(ripieghi) > 1:
        print(f"FRASE DI RIPIEGO in {len(ripieghi)} ordini ({', '.join(ripieghi)}): al massimo in uno per giro, e mai due turni di fila "
              "sullo stesso pezzo. Con più casi dubbi si rileggono le cronache e lo si dice a Davide (28 dic)")
        ok = False
    if not tn.startswith("pre") or ecc:
        print("SONNO (riga da scrivere a Davide in cima al batch): " + ("NON CONSEGNARE, sonno fuori regola per " + ", ".join(bloc) if bloc else "eccezioni: " + "; ".join(ecc) if ecc else "regola rispettata, nessuno dorme fuori dal Pre-dawn"))
    if tn.startswith("mid"):
        print("CONSIGLIO: c'e' un progetto grande, nuovo o irreversibile da discutere stanotte? (02c 15)")
        print("NOTTE: dopo questi resoconti si consegnano insieme Pre-dawn e Morning")
    return ok


def stampa(P, turno, casella, solo=None):
    """Blocchi pronti da consegnare: nome intero, turno, casella e conteggio sopra ogni blocco, un blocco di codice su una riga, nell'ordine dell'app."""
    if turno not in TURNI or type(casella) is not int or casella not in (1, 2):
        raise ValueError("indicare turno e casella effettiva 1 o 2")
    if casella == 2 and turno != "Morning":
        raise ValueError("la riserva in casella 2 è solo per Morning")
    fence = "`" * 3
    chiavi = sorted(P, key=lambda g: min(ORDINE.index(n) for n in re.split(r"[+ ,/]+", g.strip())))
    out = []
    for k in chiavi:
        if solo and k not in solo: continue
        testa = f"**{NOMI.get(k, k)}** · {turno} · casella {casella} · {len(P[k])}"
        if solo: testa = f"**Sostituisci il blocco di {k}**\n\n" + testa
        out.append(f"{testa}\n{fence}\n{P[k]}\n{fence}")
    return "\n\n".join(out)


def impronta(t):
    x = 7
    for c in t: x = (x * 31 + ord(c)) % 1000000007
    return f"{len(t)}/{x}"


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


def autotest():
    """Ogni controllo deve scattare sul suo esempio sbagliato, e un blocco buono deve passare. Da lanciare in ogni sessione nuova."""
    _DA_AERYTH = "Give Iris one of your Frozen Embers to keep in her own pack. Then wire the second hotplate on the upper forge terrace, as many as you can."
    _A_IRIS = "Take the Frozen Ember Aeryth gives you to keep in your own pack. Then turn lathe tool blanks from chromium steel on the new metal lathe, as many as you can."
    casi = [
        ({"Julia": "Ask Roger to check the workbench."}, dict(turno="Noon"), "Roger è assente"),
        ({"Iris": "Rifle the second barrel on the mechanical rifling bench. If it is already finished, go straight on to the third, all shift.",
          "Durin": "Brace the ball mill frame with Fabbro. If the frame is already done, go straight on to forging the steel balls, as many as you can."}, dict(turno="Noon"), "FRASE DI RIPIEGO in 2 ordini"),
        ({"Varrik": "Through the speaking tube tell Aron to service the screw press on the upper forge terrace, his first job, and to tell you aloud how it stands."}, dict(turno="Noon"), "manutenzione di Aron"),
        ({"Julia": "Through the speaking tube ask Aron aloud how the lathe bed boring machine and the great power plant stand."}, dict(turno="Noon"), "manutenzione di Aron"),
        ({"Iris": "Ask Drone 43 to inspect the charging station."}, dict(turno="Noon"), "Roger è assente"),
        ({"Vera": "Meet Drone43 at the gatehouse."}, dict(turno="Noon"), "Roger è assente"),
        ({"Nyx": "Go east to Bright Jungle, gathering shells on the way."}, dict(turno="Afternoon", dove={"Nyx": "Wild Shore"}), "lungo la strada"),
        ({"Nyx": "Go north to Bright Jungle."}, dict(turno="Evening", dove={"Nyx": "Wild Shore"}), "si va a east"),
        ({"Nyx": "Go east to Volcanic Mouth."}, dict(turno="Evening", dove={"Nyx": "Wild Shore"}), "non risulta un confine"),
        ({"Nyx": "Go east to Dire Jungle, gathering resin from every tree you pass."}, dict(turno="Evening", dove={"Nyx": "Bright Jungle"}), "dentro la frase del viaggio"),
        ({"Nyx": "Fill your woven bark basket with shells. Then go east to Bright Jungle."}, dict(turno="Evening", dove={"Nyx": "Wild Shore"}), "lavoro prima del salto"),
        ({"Aeryth": "Staying in Inside Crashed UFO, look through your Light Glass plate and call what you see."}, dict(turno="Noon"), "la Light Glass si ordina con verbo e scopo"),
        ({"Aeryth": "Staying in Inside Crashed UFO, hide in the green cloud of your Mist Stone."}, dict(turno="Noon"), "deve tornarci"),
        ({"Durin": "With your structural intuition read the lower deck and lead the team on."}, dict(turno="Noon", dove={"Durin": "Inside Crashed UFO"}), "Staying in Inside Crashed UFO"),
        ({"Varrik": "Forge three light steel shields for Kacia Binva, Arzazi and Aron."}, dict(turno="Afternoon"), "turno non pieno"),
        ({"Aeryth": "Use your Light Glass plate to see the warm heat bloom of Drone163 through the strong room door, telling Vera aloud whether he moves. Then wire alarm bells in Zone D to the contact switches of both gates, as many as you can."}, dict(turno="Evening"), "Light Glass nerfato"),
        ({"Varrik": "Keeping your alien pieces in your pack, count every kind of salvage on the inner apron. Then forge for each of Kacia Binva, Arzazi and Aron a light round steel shield with a leather arm strap and a steel tipped spear. Then hang a caged electric lamp outside the bars of the strong room, as many as you can."}, dict(turno="Afternoon"), "col manico"),
        ({"Durin": "Ask Kacia Binva in Zone D to set out at dusk a tray of roast goat, fish, fruit, seeds and a pinch of salt for the strong room. Then with your structural intuition read the deep tubes for the pale bauxite and mark the richest seam with chalk for Drogath and Gromm. Then read the muscovite pegmatite intrusion where the fluorite and molybdenite lie and mark with chalk the cassiterite, the heavy black tin stone."}, dict(turno="Afternoon", dove={"Durin": CASA}), "nessun lavoro che produce"),
        ({"Drogath": "Staying in Inside Crashed UFO, load your Gatling gun with forty rounds."}, dict(turno="Noon"), "armor piercing"),
        ({"Julia": "Using none of your alien pieces finish the carriage, then rest."}, dict(turno="Evening"), "BLOCCO SONNO"),
        ({"Iris": "x" * 496}, dict(turno="Noon"), "lungo 496"),
        ({"Iris": "Fit the cross-slide screw."}, dict(turno="Noon"), "caratteri"),
        ({"Baldrik": "At your workbench wire the Volt to the pump, then file the bearing blocks, as many as you can."}, dict(turno="Noon"), "il Volt non esiste piu'"),
        ({"Nyx": "Give Calla one of your Ray Guns to keep in her own pack, then set snares on the goat runs, as many as you can."}, dict(turno="Noon"), "gli oggetti alieni solo ai nostri"),
        ({"Aeryth": "On the Central Promenade lay your Frozen Embers along the bars, then put the Frozen Embers back in your pack."}, dict(turno="Noon"), "senza il numero"),
        ({"Iris": "Walk to the leather workshop carrying nothing and ask Kacia for furs."}, dict(turno="Noon"), "negazione sui pesi"),
        ({"Varrik": "Staying in Inside Crashed UFO, pack the alien stones you find."}, dict(turno="Noon"), "alien artifact, not stone"),
        ({"Nymeris": "Staying in Inside Crashed UFO, fire your Ray Gun at every alien you see."}, dict(turno="Noon"), "bare hand"),
        ({"Nymeris": "Staying in Inside Crashed UFO, fire the Ray Gun in your bare hand, which almost melts rock."}, dict(turno="Noon"), "parola che limita"),
        ({"Baldrik": "Using none of your alien pieces, show Midfinger how to bore the bearing blocks."}, dict(turno="Noon"), "Midfinger e' partito"),
        ({"Gromm": "Carry the steel to King at the gate."}, dict(turno="Noon"), "King e' partito"),
        ({"Gromm": "With your great troll strength lift and hold for Gundren at his armor on the upper forge terrace."}, dict(turno="Noon", assenti=["Gundren"]), "Gundren e' fuori zona"),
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
        ({"Gromm": "With your great troll strength and the capstan winch haul the ore up the skid way to the upper forge terrace."}, dict(turno="Noon"), "argano senza 'motorized'"),
        ({"Gromm": "Before you sleep, ask Arzazi for twenty meters of thick rigging cordage. Then go to your own sleeping place and sleep until dawn."}, dict(turno="Pre-dawn"), "dorme in questo turno"),
    ]
    # note: non bloccano il batch, ma devono comparire
    note = [
        ({"Gromm": "On the Central Promenade hew with your steel troll pick a deep square basin into the basalt floor."}, {}, "NOTA: SCAVO"),
        ({"Vera": "Teach Gundren Ironskin to read your map until he traces the exit. Fold the map. Give it to Gundren."}, dict(turno="Midnight"), "Gundren Ironskin, alleato autonomo"),
        ({"Nyx": "Go east to Bright Jungle, taking first your two pelts."}, dict(turno="Evening", dove={"Nyx": "Wild Shore"}), "viaggio da solo"),
        ({"Nyx": "Go east to Dire Jungle."}, dict(turno="Evening", dove={"Nyx": "Bright Jungle"}), "forma piena"),
        ({"Nyx": "Staying in Wild Shore, fill your woven bark basket with shells for your resin tree cache."}, dict(turno="Noon", dove={"Nyx": "Wild Shore"}), "bastano poche parole"),
    ]
    falliti = 0
    for elenco, blocca in ((casi, True), (note, False)):
        for P, kw, atteso in elenco:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                esito = _controlla_testi(P, **kw)
            if (blocca and esito) or atteso not in buf.getvalue():
                falliti += 1
                print(f"AUTOTEST FALLITO: atteso '{atteso}' per {P}\n{buf.getvalue()}")
    buoni = {"Gromm": "With your great troll strength lift and hold every heavy piece for Baldrik, Iris and Julia at the new metal lathe on the upper forge terrace as they show you, carrying from the terrace stores the motor, the steel and the tools they ask for.",
             "Aeryth": "Staying in Inside Crashed UFO, follow Durin room by room behind Ironcrown's Aegis, hidden from every eye in the green cloud of the Mist Stone in your gloved left hand. With elven precision, hearing and night vision, reading the light and air shimmer, call every alien you see to Nymeris and fire your Ray Gun that melts clean through anything in your bare right hand from the shield's edge. Wrap the Mist Stone in your pack.",
             "Nyx": "Go east to Dire Jungle, your directional sense of smell and fast reflexes keeping you clear of the swamp pools and of every danger."}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        esito = _controlla_testi(buoni, turno="Evening", dove={"Gromm": CASA, "Aeryth": "Inside Crashed UFO", "Nyx": "Bright Jungle"})
    if not esito:
        falliti += 1
        print("AUTOTEST FALLITO: i blocchi buoni non passano\n" + buf.getvalue())
    # un passaggio scritto bene dai due lati, con le schede: nessuna riga PASSAGGIO ne' GEAR
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        _controlla_testi({"Aeryth": _DA_AERYTH, "Iris": _A_IRIS}, turno="Midnight",
              gear={"Aeryth": "Frozen Ember x12, Mist Stone x2, alien Ray Gun x7, Light Glass", "Iris": "alien Ray Gun, Light Glass"})
    if "PASSAGGIO" in buf.getvalue() or "GEAR:" in buf.getvalue():
        falliti += 1
        print("AUTOTEST FALLITO: il passaggio scritto bene viene segnalato\n" + buf.getvalue())
    # 30 dic: la scheda scrive «Thirty-Six-Sided Cube» coi trattini, il prompt senza: è lo stesso oggetto
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        _controlla_testi({"Vera": "Read Baldrik the signs on your Thirty Six Sided Cube, which holds the aliens' knowledge, then pack the Cube."},
              turno="Evening", gear={"Vera": "Thirty-Six-Sided Cube"})
    if "GEAR:" in buf.getvalue():
        falliti += 1
        print("AUTOTEST FALLITO: un nome col trattino sulla scheda non viene riconosciuto\n" + buf.getvalue())
    # 16 dic, 20:33: un artefatto lasciato fisso in un impianto non deve tornare nello zaino, e la nota IMPIANTO compare
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        _controlla_testi({"Julia": "With Varrik build a stone cold cell in the pantry of Zone D, walls of two brick courses packed with dry ash and a tight oak door. Set four of your Frozen Embers fixed in place in its iron wall cage, until frost covers the inner wall. Then hang the dried meat inside, as much as you can."}, turno="Noon")
    if "deve tornarci" in buf.getvalue() or "IMPIANTO" not in buf.getvalue():
        falliti += 1
        print("AUTOTEST FALLITO: l'impianto fisso scritto bene viene segnalato, o manca la nota\n" + buf.getvalue())
    # 17 dic, 03:28: la veglia di Nyx con la Mist Stone nel ciondolo (02a2 V11) non chiede il ritorno nello zaino
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        _controlla_testi({"Nyx": "Walk the wall and the ash slope from cover to cover within call until dawn, hidden in the green cloud of the Mist Stone in your open chest locket, your Ray Gun that melts anything a valley away ready in your bare hand. With your directional sense of smell and night vision, name aloud to Durin every beast and stranger and which way it comes from, and wake him at any that comes on. At dawn snap your chest locket shut."}, turno="Pre-dawn")
    if "deve tornarci" in buf.getvalue() or "contenitore senza" in buf.getvalue():
        falliti += 1
        print("AUTOTEST FALLITO: il ciondolo di Nyx viene segnalato\n" + buf.getvalue())
    # 27 dic, 00:10 (Davide): il conteggio detto a voce in coda a un lavoro non e' piu' bloccato
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        esito = _controlla_testi({"Gromm": "With your great troll strength haul the full bast sacks of white saltpeter crust on the Brak, your hovering cart, from the deep geothermal pools to the chemistry laboratory door, as many as you can, and tell Kacia Binva aloud how many sacks you stacked there."}, turno="Morning", dove={"Gromm": CASA})
    if not esito or "rapporto a voce" in buf.getvalue():
        falliti += 1
        print("AUTOTEST FALLITO: il conteggio a voce in coda a un lavoro viene bloccato\n" + buf.getvalue())
    buf = io.StringIO()  # una frase di ripiego sola, in un ordine solo, passa
    with contextlib.redirect_stdout(buf):
        _controlla_testi({"Iris": "Rifle the second barrel on the mechanical rifling bench. If it is already finished, go straight on to the third, all shift."}, turno="Noon")
    if "FRASE DI RIPIEGO" in buf.getvalue():
        falliti += 1
        print("AUTOTEST FALLITO: una sola frase di ripiego viene bloccata\n" + buf.getvalue())
    # 31 dic: la strada di Cliffs Foot, "high basalt shelf", e' una cengia e non uno scaffale
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        esito = _controlla_testi({"Aeryth": "Go south to Volcanic Mouth with Durin and Gromm along the high basalt shelf, leading from well ahead by elven hearing, hidden from every eye in the green cloud of the Mist Stone in your open chest locket, Ray Gun at your hip ready to aim, naming aloud to Durin every beast and stranger, how many and how far, keeping the group wide of every danger and snapping your chest locket shut when you arrive."}, turno="Noon", dove={"Aeryth": "Cliffs Foot"})
    if not esito or "contenitore senza" in buf.getvalue():
        falliti += 1
        print("AUTOTEST FALLITO: la cengia di basalto viene presa per uno scaffale\n" + buf.getvalue())
    print("AUTOTEST OK: " + str(len(casi) + len(note) + 7) + " casi" if not falliti else f"AUTOTEST: {falliti} casi falliti, lo script non e' affidabile")
    return not falliti


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: sys.exit(0 if autotest() else 1)
    elif a[0] == "ora": print(adesso())
    elif a[0] == "orari": [controlla_orari(f) for f in a[1:]]
