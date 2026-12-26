# Avasta – Script di controllo dei prompt, il codice: parte 1 di 2 (09c)

Copia esatta di `/home/claude/work/check.py` del 15 dicembre 2026 alle 21:37 (orologio), fatta con un programma. Lo script non entra più in una lettura sola, quindi è in **due parti**: qui l'inizio (le liste di questa partita e le parole da cercare), in **`09c2`** il resto (la funzione `check`, la stampa, gli orari, l'autotest). Che cosa controlla e come si usa: `09`, `09b` e, per i tre controlli del 15 dicembre sera, `09d`.

**In una sessione nuova**: ricopiare in `check.py` il blocco qui sotto, poi **due righe vuote**, poi il blocco di `09c2`. `python3 check.py` deve dire **"AUTOTEST OK: 38 casi"**, e `python3 check.py confronta 09c-script-check-py.md 09c2-script-check-py-parte-2.md` deve dire che le copie sono uguali allo script.

Regole nuove del 15 dicembre (il perche' e gli esempi stanno in `02a` F, A2, B2 e B5, e in `02a3`):
1. **Posto caldo obbligatorio** per fondere, colare, forgiare e **per ogni riscaldamento**, tempra, rinvenimento, ricottura e spegnimento compresi: "at the electric arc forges", "in the big arc furnace", "brick kiln". Senza il posto il narratore accende il carbone (Aeryth al Noon, Iris e Aeryth all'Afternoon del 15). Segnalati anche "forge hearth", "charcoal", "seasoned logs".
2. **Il carretto** si scrive "the Brak, your hovering cart": "Repel Cart" e "Brak" da solo sono segnalati. Dentro la forma piena le quattro Repel Stones non chiedono ne' la frase d'effetto ne' il ritorno nello zaino (`02a` F).
3. **Ray Gun**: le frasi vecchie ("that melts rock", "craters rock", "punches through metal") sono segnalate. Dal 15 dicembre e' "that melts clean through anything", o "that melts anything a valley away" per uno sparo lungo.
4. **Le tre veglie** (`02a2` B7 bis): servono "from cover to cover", "within call" e la modalita (sveglia con un nome, oppure "fire on sight" con la classe del bersaglio).
5. **Doti di razza** (`02a3` parte D): `DOTI` e `_razza()`. Lo script guarda la razza e segnala la dote che manca dove l'azione la chiede. E' una NOTA, non una REGOLA.
6. **Light Glass**: segnalata a chi ne ha una e controlla qualcosa senza nominarla; valgono come effetto anche "hot spot", "hot plume", "runs hot", "hot swelling", "raw sore" e "cools unevenly", non solo "heat bloom".
7. **King e Krystil** tolti da `ABITANTI` e messi in `PARTITI` (morti il 15 dicembre). `ASSENTI` e' vuota e il ramo "fuori zona" resta provato con `assenti=["Aron"]`. **"eastern brick kiln"** non e' piu' letto come parola di direzione.
8. **Pezzi alieni nello zaino**: regola ritirata il 15 dicembre alle 20:45 (Davide). `PEZZI_ALIENI` e' vuota: la frase "keeping your alien pieces in your pack" non si chiede piu', i pezzi si controllano nel Gear sul sito (`20`, `21b` B3.1).
9. **Tre controlli nuovi** (15 dicembre, 20:59): GEAR, PASSAGGIO e abitante che dorme. Sono spiegati in `09d`, insieme alle parole innocenti che lo script segnala.

```python
"""Controllo dei prompt di Avasta (copia esatta nei documenti 09c, parte 1, e 09c2, parte 2).
In una sessione nuova: ricopiare in /home/claude/work/check.py il blocco di 09c, due righe vuote, il blocco di 09c2, poi
    python3 check.py                                   # autotest: deve dire AUTOTEST OK
    python3 check.py confronta 09c-script-check-py.md 09c2-script-check-py-parte-2.md  # le copie sono uguali allo script?
A ogni batch (i testi stanno in un file json, unica fonte dei testi):
    from check import check, stampa
    check(P, turno='Evening', dove={...}, sonno={...}, gear={...})   # P = {personaggio: testo}; dove = {personaggio: zona}; gear = voci delle schede
    print(stampa(P, 'Evening'))                           # blocchi pronti da consegnare, nell'ordine dell'app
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
ABITANTI = ["Kacia", "Arzazi", "Aron", "Lollino"]  # Lollino a deleghe (14 dic 23:35); King e Krystil morti (15 dic 14:36)
ASSENTI = []                                        # abitanti fuori zona: nessuna delega finche' non tornano (da aggiornare)
PARTITI = ["Gundren", "Bobo", "Labrador", "Midfinger", "King", "Krystil"]  # partiti, morti o da ignorare: mai nei blocchi (02d 24; Midfinger non gioca piu', 14 dic 11:47; Lollino tornato con Gundren, 14 dic 23:33; Gundren indipendente, da ignorare, 14 dic 23:35; King e Krystil hanno finito i crediti, hanno girovagato e sono morti, 15 dic 14:36)
ESECUTORI = ["Gromm", "Drogath"]                    # intelligenza bassa: troll, orchi
ELFI = ["Iris", "Aeryth", "Nymeris"]   # vedono gia' al buio: per loro la Light Glass porta solo il calore (11 dic, 14:57)
NANI = ["Varrik", "Baldrik", "Durin"]               # intuito strutturale: leggere, tagliare, costruire, la pietra
UMANI = ["Vera", "Julia"]                           # "Fast learner": quando impara o insegna
CATFOLK = ["Nyx"]                                   # "Directional sense of smell", "Fast reflexes", "Night vision"
# 15 dic, 14:20 (Davide): una Light Glass a testa a tutti i nostri non troll. Niente ai troll, agli abitanti, ai personaggi di altri giocatori.
LIGHT_GLASS = [n for n in ORDINE if n not in ESECUTORI]   # Vera, Iris, Julia e Baldrik la ricevono da Varrik: finche' non e' sulle schede la NOTA puo' uscire presto
# Doti di razza, con le parole della scheda (02a parte D). Per ogni razza: (quando serve, parola da trovare, che cosa scrivere)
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
def _razza(n):
    if n in ESECUTORI: return "troll"
    if n in NANI: return "nano"
    if n in ELFI: return "elfo"
    if n in CATFOLK: return "catfolk"
    if n in UMANI: return "umano"
    return None
# regola fissa (11 dic, 00:48): i catfolk dormono al Morning e lavorano al Pre-dawn
SONNO_DI = {n: "Morning" for n in CATFOLK}
PEZZI_ALIENI = []                                   # regola ritirata il 15 dic alle 20:45 (Davide): la frase non si scrive piu', i pezzi si controllano nel Gear sul sito (20, 21b B3.1)
CASA = "Volcanic Mouth"
PRODUCE = r"\b(distilling|harvesting|varnishing|assembling|dissolving|collecting|sharpening|dissolved|gathering|assembles|distiling|quenching|hammering|soldering|dissolves|annealing|varnishes|tempering|distilled|harvested|collected|varnished|repairing|chiseling|polishing|quarrying|sharpened|assembled|stitching|planting|pressing|quarries|sharpens|crafting|distiled|collects|training|twisting|teaching|spinning|harvests|dissolve|carrying|annealed|assemble|quenched|chiseled|polished|stitches|braiding|stacking|mounting|gathered|grinding|smelting|polishes|building|stitched|bottling|quarried|quenches|tempered|crushing|drilling|repaired|riveting|soldered|hammered|distills|distils|harvest|winding|hanging|bottled|shaping|pouring|turning|salting|lapping|glazing|gathers|hammers|rolling|planted|casting|trained|cutting|mounted|teaches|bolting|builded|growing|carried|anneals|twisted|smelted|hunting|crushes|stacked|cooking|carving|collect|teached|packing|hauling|melting|boiling|varnish|crushed|spinned|weaving|sharpen|tanning|milling|braided|smoking|riveted|fitting|forging|solders|running|carries|grinded|drilled|drawing|bottles|brewing|sorting|tempers|distill|carting|welding|repairs|fishing|presses|pressed|chisels|crafted|raising|loading|mending|digging|glazed|rolled|curing|fitted|cutted|raised|twists|sawing|fished|boiled|solder|raises|glazes|shaped|drills|lapped|rivets|drawed|smoked|firing|distil|hauled|sorted|crafts|ground|mended|mining|braids|taught|welded|polish|carved|stitch|digged|forges|brewed|casted|gather|repair|hammer|laying|chisel|builds|making|loaded|winded|cooked|weaves|forged|wiring|grinds|turned|hunted|filing|drying|bottle|carted|tanned|weaved|melted|bolted|carves|poured|smokes|milled|quarry|mixing|packed|temper|trains|plants|salted|growed|mounts|smelts|towing|stacks|hanged|fishes|runned|sewing|baking|quench|anneal|shapes|cures|casts|dries|fired|packs|filed|press|braid|cured|grind|pours|bolts|cooks|makes|twist|baked|wired|hangs|mixed|glaze|hunts|files|carts|towed|smelt|mixes|tying|forge|winds|layed|mends|drill|sewed|maked|build|rolls|built|train|teach|welds|plant|salts|drawn|fires|sawed|wound|crush|rivet|grows|carve|mount|weave|dried|boils|raise|mines|loads|brews|carry|wires|hauls|shape|mills|stack|smoke|sorts|turns|mined|draws|melts|craft|spins|bakes|melt|cook|drew|mend|wire|grow|fits|fish|hang|hunt|wind|tans|bolt|sewn|laid|lays|spin|load|fire|sawn|bake|haul|boil|mill|cast|draw|brew|make|cuts|cart|spun|mine|laps|saws|made|tows|runs|ties|hung|sews|sort|pack|weld|pour|tied|file|cure|digs|roll|salt|turn|sew|dig|ran|tan|lay|mix|lap|saw|run|fit|cut|tie|dug|dry|fed|tow)\b"
CASELLE = {"pre-dawn": 1, "morning": 2, "noon": 3, "afternoon": 4, "evening": 5, "midnight": 6}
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
# attenzione ai pericoli fuori casa (11 dic, 12:02; 02e 28 e 30): in queste zone basta la forma corta, in tutte le altre
# (pericolose o mai viste) serve la forma piena, col posto da evitare preso dai resoconti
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
NPC = r"\b(Kacia|Aron|Krystil|Arzazi|Lollino|King|Gundren|Midfinger)\b"
ALIENO = r"\b(Ray Guns?|alien weapons?|artifacts?|floating plates?|Untrue Mirror|Light Glass|Talking Stone|power cells?|alien devices?|whole devices?)\b"
# artefatti che si usano fuori dallo zaino e ci devono tornare nello stesso blocco (02d 22 e 24); Light Glass e Ray Gun si portano addosso
RITORNO = (r"\b(Mist Stones?|Repel Stones?|Repeated Motion Stones?|Soft Metal Sheets?|Boiling Stones?|Bent Space Lens|Wind Spheres?|Untrue Mirror|"
           r"Talking Stones?|Place Memory Stones?|Jumping Stones?|Perturbing Stones?|Observed Stones?|Shrieking Stones?|Light Stones|Frozen Embers|"
           r"Three Sided Plate|Thirty Six Sided Cube|Heavy Pebbles|Delayed Metal [Ss]heets?|Repelling Twins|Slow Falling Dust|power cells?)\b")
# frase d'effetto di ogni artefatto usato (11 dic, 10:16-10:33): segno che deve esserci, frase lunga / corta (tabella in 13b)
EFFETTI = {
 r"Light Glass": (r"heat bloom|orange glow|warm or cold|\bheat\b|hot spots?|hot plumes?|hot swelling|runs? hot|running hot|cools? unevenly|raw sores?", "Use your Light Glass plate to see the warm heat bloom of every alien / ogni frase del controllo termico in 02a3 (hot spot, hot plume, runs hot, hot swelling, cools unevenly)"),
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
                "Alien Language Handbook", "Alien Sound Handbook"]
GEAR_RE = r"\b(" + "|".join(re.escape(x) for x in OGGETTI_GEAR) + r")s?\b"
DAI = r"\b([Gg]ive|[Gg]ives|[Gg]iving) "
DIREZ = r"(north|south|east|west|northeast|northwest|southeast|southwest)"
VIAGGIO = r"\b(go|goes|walk|ride) " + DIREZ + r" to " + ZONE
COSTRUISCE = (r"\b(build|building|make|making|forge|forging|fit|fitting|assemble|assembling|mount|mounting|cast|casting|bore|boring|"
              r"wind|winding|mill|milling|grind|grinding|rivet|riveting|weld|welding)\b")
LINT = [
 (r"\b(rest|rests|resting|sleep|sleeps|sleeping|nap|to bed|night off)\b", "riposo o sonno fuori dal Pre-dawn: serve un lavoro vero", "nonpredawn"),
 (r"\btell (Kacia|Aeryth|Durin|Baldrik)\b[^.]*\b(how many|what|aloud)\b", "rapporto a voce di routine", None),
 (r"\bask \w+ the way\b", "strada chiesta invece che scritta", None),
 (r"\bhow many hours\b|\bhow long\b", "richiesta di tempi", None),
 (r"\b(north|south|east|west|northeast|northwest|southeast|southwest)(ward|wards|ern)?\b", "parola di direzione (rischio cambio di zona)", "direction"),
 (r"\bit is yours\b|\bis yours\b", "pronome ambiguo in un discorso riportato", None),
 (r"\b(notes?|logbook|write down|draw|sketch a)\b", "appunti o disegni", "notes"),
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
 (r"\b(on|along) (the|your) way\b|\bas you (go|travel|walk|pass)\b|\balong the road\b|\ben route\b|\bwhile (traveling|travelling|walking)\b",
  "raccolte o lavori lungo la strada: finiscono prima del cammino e il tempo non basta per il confine (2-3 dic). Prima fai qui, poi vai (02e 29)", None),
]


def _frasi(t):
    return [x for x in re.split(r'(?<=[.!?])\s+', t.replace("L.U.N.A.", "LUNA").strip()) if x]
```
