# Ironhaven · Progetti aperti

[Stato](../stato.md) · [Scorte e rese](scorte.md) · [Giro](../operativa/giro.md) · [Decisioni](decisioni.md#sistema-degli-ordini-semplificato)

Tabella di lavoro per scrivere gli ordini (Davide, 27 dicembre 2026). Ogni progetto ha un obiettivo che si riconosce finito, pezzi grossi fatti in parallelo, chi li fa, le scorte che servono e lo stato preso da cronache e Gear. Aspetta solo un pezzo che dipende davvero da un altro. Tre o quattro progetti aperti insieme, così si finiscono. La riga di un progetto vale come sua scheda. **Le quantità non si scrivono qui**: quanto c'è di una cosa sta solo nelle [scorte](scorte.md), e quanto rende un turno nelle [rese](scorte.md#rese-per-turno) (Davide, 29 dicembre 2026). Nello «Stato» si dice a che punto è il pezzo, senza il numero; nella colonna «Serve» che cosa serve, e quanto ne serve se conta. `pagina.py` rifiuta una quantità di scorta scritta in questa pagina. A ogni giro si aggiorna la colonna dello stato, poi si dà a ognuno il pezzo più grosso che può fare adesso; chi non ha un pezzo prepara le scorte dei progetti in arrivo.

**Titoli, obiettivi e righe dei progetti sono in inglese**, perché vanno così come sono sulla [pagina per il telefono](../operativa/pagina.md) (Davide, 29 dicembre 2026); un turno si nomina sempre col mese, «Midnight of Dec 29», ed è il «quando» del pezzo. Restano in italiano i nomi delle colonne e delle parti, questa introduzione e i «Lavori fissi», che sulla pagina non vanno.

La storia dei passi da 1 a 25 resta in [scala.md](../storico/riordino-2026-12-31/scala.md) e [progetti.json](../storico/riordino-2026-12-31/progetti.json), che non si aggiornano più a ogni turno.

Ogni «Stato» comincia con un segno: ✅ fatto, 🔄 si lavora adesso, ⬜ da fare, ⏸️ o ⏹️ fermo. Un progetto finito porta «Project finished», uno fermo la riga che comincia con `>`.

**Ultimo aggiornamento** · Noon del 2 gennaio (`2027-01-02_10`), con gli ordini dell'Afternoon del 2 gennaio riletti dal server.

**In ordine d'importanza** · Brak II primary source · Aluminum-lithium alloy · Armor piercing ammunition · Barrel shop · Selector telephone · Motorized spinning wheel · Mine rails · Home safety, earthquake and fire

Qui sta lo stato di ogni pezzo e chi lo fa adesso. Quanto c'è di ogni cosa sta nelle [scorte](scorte.md). Che cosa guardare al prossimo giro, e che cosa cambia se un pezzo non riesce, sta nelle [attese](../attese.md) ([dove sta che cosa](../operativa/dove.md)).

## 1. Armor piercing ammunition

> **On hold** (Davide, Dec 28, 03:46): sabots, penetrators, primers, cases and assembly are stopped. Since 13:19 the powder too: the batches already started get finished and all the black powder goes to Gundren.

**Obiettivo** · **300 complete rounds**, sabot with penetrator and everything else, **with the materials the game already uses**: sabots of aluminum-lithium alloy [made at home](#7-aluminum-lithium-alloy) (Davide, Dec 28, 03:29), brass cases and primer cups, tungsten steel penetrators, black powder ([Davide, Dec 28, 03:06](decisioni.md#trecento-colpi-coi-materiali-ideali)). All the powder there is goes to Gundren (Davide, Dec 28, 13:19): where to get more is decided when Davide reopens. **Davide's priority**, Dec 25. How many of each piece there are is in the [stock](scorte.md).

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Saltpeter crust | — | — | ⏹️ **No longer collected** (Davide, Dec 28, 13:19). Finished at the Noon of Dec 28: Nymeris worked the last sack |
| Refined saltpeter | — | — | ⏹️ No longer needed for powder (Davide, Dec 28, 13:19). It stays in store |
| Black powder | — | — | ⏹️ **Production closed** (Davide, Dec 28, 13:19). Evening of Dec 28 ✅: Varrik gave Gundren all the powder; some containers are in his pack, the others in a padded crate next to the loading bench ([decision](decisioni.md#polvere-nera-basta-produrla-tutta-a-gundren)) |
| Tungsten penetrators | Iris at the lathe; stopped since Dec 28; at the Noon of Dec 28 only Varrik's form tool | Tungsten steel, gauges | ⏸️ **Stopped** in the padded crate since Dec 22, there are fewer of them than finished cases. By hand they were the **bottleneck**. Noon of Dec 28 ✅: Varrik's form tool and stop, a penetrator done in a single pass fits Iris's gauges. Production stopped until Davide reopens |
| Sabots | Iris | Alloy sheet from the ship; then aluminum-lithium alloy made at home (Davide, Dec 28, 03:29) | ⏸️ **Production on hold** (Davide, Dec 28, 03:37): the materials for the alloy come first. The finished ones are on the loading bench. The uncut alloy struts come off the Brak II ([Davide, Dec 29](decisioni.md#la-centrale-più-potente-mai-vista)) |
| 14.50 mm cases | Motorized press | Brass cups | ✅ Made and counted as valid |
| Copper primers | — | — | ✅ Loaded on Dec 23; the seat of the cases is cut to that size |
| Brass primers | Nymeris | Damp mix, Iris's cups with anvil | ⏸️ Stopped: cups to load when Davide reopens |
| Cartridge assembly | Julia with Lollino at the loading bench | All the pieces above | ⏸️ Bench ready since the Pre-dawn of Dec 28; **assembly stopped**, first lot with all the finished penetrators when Davide reopens |
| Test firing one round | To decide | One finished cartridge | ⏸️ At the proofing bunker, after the first lot |

**Scorte da tenere** · zolfo per l'acido. Carbone e potassa solo quando Davide riapre.

## 2. Brak II primary source

**Obiettivo** · **Prometheus** is the name of the alien power plant ([Davide, Dec 31](decisioni.md#la-centrale-si-chiama-prometheus)). First controlled start of the alien source, with working cooling and a proven stop: **reached at the Midnight of Dec 28**. Now a **self-sufficient** source, one that runs its own pump without the VOLT, and whose **power is known** ([Davide, Dec 29](decisioni.md#fonte-autonoma-e-potenza-misurata)). **Final goal: the plant running at its maximum power**, enough for a whole ship and a whole city ([Davide, Dec 30, 09:45](decisioni.md#la-centrale-deve-reggere-una-nave-e-una-città)). Opening the source still needs Davide's yes, for safety.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Name of the fluid and purpose of the source | Vera and Baldrik | Lexicon, schematic | ✅ Written on the schematic in Baldrik's Gear, never said in the story after three attempts: the name of the fluid is not asked again. What the source is and how much energy it can give, Baldrik says during the start, with the machine in front of him ([Davide, Dec 29, 08:50](decisioni.md#prima-si-prova-la-fonte-poi-si-decide-a-che-serve)) |
| How Prometheus makes its energy | Vera with the Cube, Baldrik | Thirty Six Sided Cube, where the knowledge is ([Davide, Dec 31](decisioni.md#come-prometheus-genera-energia)) | ✅ Afternoon of Jan 1: an enclosed reaction core makes heat and electricity at the same time; stabilizer and routing modules steady the current, the alien mesh carries it to the copper bars, and water takes the heat away all the time. Which reaction it is, the Cube does not say |
| Useful artifacts, from the Cube | Vera | Thirty Six Sided Cube ([Davide, Dec 31](decisioni.md#gli-artefatti-utili-cercati-nel-cubo)) | ✅ Evening of Jan 1: only two help Prometheus, and both are already on it: Frozen Embers take the heat out of bars, lugs and pockets, so it can give more current; Boiling Stones drive the thermal pump. A Perturbing Stone near the strong current is dangerous. Repelling Twins hold things apart without touching. The others give no power |
| Cooling pump | Baldrik | — | ✅ With pipes, gaskets and switch, tested in a closed loop with no leaks; in Baldrik's Gear |
| Pump connected to the alien loop | Baldrik | Brak II on the Central Promenade, source shut and off | ✅ Morning of Dec 28: pump fixed to the Brak II frame, pipes to the cooling ports, water from the tank; it runs on the VOLT with no leaks |
| Cooling radiator | Baldrik | Copper pipes, headers, flanges for the pump pipes | ✅ Afternoon of Dec 28: bolted to the Brak II frame next to the pump, flange to flange; 3.5 liters of water, air bled, the pump runs on the VOLT and every joint is dry |
| Heavy output cables and switches | Varrik | Copper ingots, drawing bench | ✅ Evening of Dec 28: lugs bolted to the output terminals of the source, two-pole knife switch mounted on its base beside it |
| Control panel with interlocks | Aeryth | Aeryth's remote control | ✅ Evening of Dec 28: wired to the pump and the switch; key, stop button, pump relay and remote control open the circuit every time, proven with the lamp. It stays on Aeryth's sheet |
| Assembly on the Brak II | Baldrik leads, Varrik and Aeryth | All the pieces above | ✅ Evening of Dec 28: 📜 "leaving the whole rig fully wired, safety-tested, and sitting ready for its first startup". Source shut and off, pump tested on the VOLT |
| Remote control | Aeryth | — | ✅ Evening of Dec 28: wired to the panel, with the cable behind the shield, and tested with the pump on the VOLT; it stays on Aeryth's sheet |
| Needle gauge for the tests | Aeryth | Nickel-chromium ribbon for the shunt, panel galvanometer for the scale | ✅ Noon of Dec 28: 📜 "heavy-current moving-needle ammeter … calibrated up to 60 amperes", on Aeryth's sheet, calibrated against the gauge of the main panel |
| Steel and ceramic shield | Baldrik | — | ✅ Standing in front of the Brak II on the Central Promenade since the Morning of Dec 28 |
| First start | Baldrik, Aeryth at the panel and the remote control, Varrik at the test lamps | Successful assembly; Davide warned at the 14:35 round and at 18:52 on Dec 28 | ✅ **Midnight of Dec 28**: two starts and two stops in a row from behind the shield, pump on the VOLT, the four lamps lit by the source alone and put out by the stop button. 📜 "All four caged electric lamps burn bright and steady from the primary power source alone!" Radiator lukewarm, joints dry. Amperes not told as a number |
| Motor with no load | Baldrik leads, Aeryth starts it and reads the gauge, Varrik wires the motor | Julia's eleventh motor, finished and tested in the Evening of Dec 27: since the Pre-dawn of Dec 29 it is on the slabs next to the Brak II, with stepped pulley, switch and fuse | ✅ **Morning of Dec 29**: two starts and two stops, the motor runs 📜 "on the primary power source alone"; the pump was still on the VOLT. Amperes read aloud but not written |
| Starting cell with regulator | Baldrik; proposal, the manager chooses | One active alien cell, steel cradle, micro-YBCO mesh, motor regulator, all in Baldrik's Gear | ✅ **Noon of Dec 29**: the alien cells drive the pump by themselves, VOLT disconnected, no leaks |
| Pump driven by the source | Baldrik, Varrik and Aeryth | Starting cell, regulator relay, volts read, what Baldrik says in the Morning | 🔄 Evening of Dec 29 ✅: with the cores fitted the pump runs through the complete power plant, no leaks. Still missing: the proof that the source keeps the cell charged, at the next start |
| Needle voltmeter | Aeryth; proposal | Nickel-chromium wire in series, 12 volt batteries for the scale | ✅ Afternoon of Dec 29: scale widened to 600 volts, on Aeryth's sheet |
| Fan and big tank | Aeryth | Eleventh motor, sheet metal, fresh water | ✅ Midnight of Dec 29: tank riveted, soldered, filled and connected; the water runs cool through the radiator and every joint stays dry |
| Measured power | Aeryth, with Julia at the load | [Gauge for heavy currents](#9-instruments-and-welding), real loads | 🔄 Afternoon of Dec 30 ✅: **about 1 megawatt**, 400 volts and 2,600 amperes, steady on every strip: two Great Dynamos, and it is a minimum, because the load ended before the plant did. Evening of Dec 30 ✅: gauge up to 60,000 amperes, graphite plates and thick bars of the new load. Midnight of Dec 30 ✅: gauge mounted, load frame built next to the basin, Pre-dawn of Dec 31: the Ray Gun made the basin deep but cracked the rock, and the water leaks away. Morning of Dec 31 ✅: Julia and Fabbro built a watertight steel tank for the load, long enough for the bars. Noon of Dec 31 ✅: **1.67 megawatts**, 380 volts and 4,400 amperes, steady, cores calm. Still a minimum: the plates reached the bottom while the current was growing. Afternoon of Dec 31 ✅: frame ready for twelve plates, six more cut, the panel explained. Evening of Dec 31 ✅: **5.6 to 6.0 megawatts**, steady, cores calm, everything cool to mildly warm. Still a minimum: the plates reached the bottom before the plant gave way. Morning of Jan 1 ✅: the new plates are cut and the frame has a place for each. Noon of Jan 1 ✅: **nearly 15 megawatts**, 374 volts and 39,800 amperes, steady, the core never falters. Baldrik: there is much more in it, once cooling and outer conductors can carry the heat away. Evening of Jan 1 ✅: the ammeter reads up to 200,000 amperes. Midnight of Jan 1 ✅: **over 40 megawatts**, more than 120,000 amperes, the core stable to the end. Baldrik: the core has more in it, but copper bars, cooling and switchgear are at their limit. Next, [beyond 40](decisioni.md#prometheus-oltre-i-40-megawatt): the output is rebuilt first, then one measurement at full load |
| Cooling for more than one megawatt | Baldrik, Varrik, Iris, Aeryth and Durin | Copper pipes, one Frozen Ember, water carried aboard the cart | 🔄 Midnight of Dec 30 ✅: the whole water loop is [aboard the cart](decisioni.md#la-centrale-si-porta-in-giro-tutta-lacqua-a-bordo), pipes on every busbar and cable, knife switch cooled by water; one single Ember in the tank cooled every busbar evenly, source off. The thermal pump, from Baldrik's verdict in the [artifact study](studio-artefatti-centrale.md), is half built. Morning of Dec 31 ✅: Durin closed its ring, dry under pressure, and Iris made the three valves. Noon of Dec 31 ✅: under 4,400 amperes everything with water on it stays cool, with one Ember; only the two long bars of the load grow hot. The pump has its valves and stands ready. Afternoon of Dec 31 ✅: water on those two bars too; the pump runs by itself with one Boiling Stone and one Frozen Ember. Evening of Dec 31 ✅: Durin's two thick copper bars are drilled, piped and dry. Midnight of Dec 31 ✅, source off: bars clad in [YBCO mesh](decisioni.md#sbarre-nuove-della-centrale-rame-e-poi-rete-ybco) and bolted on, thermal pump aboard, two hand valves to choose the pump, every joint dry. Morning of Jan 1 ✅: the thermal pump drives the whole loop aboard by itself, source off, every joint dry. Noon of Jan 1 ✅: it runs to the end under nearly 15 megawatts, the bars with water hold; only the output lugs and cables without water grow hot. Afternoon of Jan 1 ✅: Iris made the hollow lugs, all dry under pressure. Evening of Jan 1 ✅, source off: two thick bars with water and alien mesh in place of the cables, the fan driven by the plant, the steam of the pump back into the tank, not a drop lost. Midnight of Jan 1 ✅: both pumps together and a second Frozen Ember hold to the end of over 40 megawatts, but the water turns hot and the bars glow with heat. To go higher it takes thicker bars, more cooling and a stronger switch. Morning of Jan 2 ✅, from the Cube: a superconducting mesh carries the heat to liquid cooled exchangers at the hot places, and closed loops take it to dense fins in the hull. Noon of Jan 2 ✅, from Baldrik: copper heat exchangers, steel radiator fins, and tungsten bismuth clamps that join the alien mesh by pressure, so that it runs unbroken from the core to the terminals. Afternoon of Jan 2: exchangers and radiators are made, the mesh is laid out and its splices counted; the alloy of the clamps is still to be found |
| Alien parts on the source | Varrik | Valve assembly, niobium conduits, environmental unit housing, niobium-YBCO mesh, routing component ([Davide, Dec 29](decisioni.md#la-centrale-più-potente-mai-vista)) | ✅ Noon of Dec 30: relay assembly and power distribution control unit in place of the tin fuses, micro-YBCO mesh along the output busbars, alien sensor panel as gauge, lit with numbers. Chilled by the Frozen Embers the plant ran clean, with no leaks |
| Logic and regulation cores | Baldrik | The names of the parts, told by Baldrik; the VOLT taken apart ([Davide, Dec 29](decisioni.md#la-centrale-più-potente-mai-vista)) | ✅ **Evening of Dec 29**: VOLT taken apart; stabilizer control unit in the stabilizer gimbal housing, rectangular control-unit module in the control unit housing, every contact flush. The pump runs through the two housings |
| New housing of Prometheus | To choose | Design of the technology thread | ⬜ Prometheus is finished first, new design included (Davide, Jan 1, 16:38). Once the housing is mounted, the thread of the reports for Ratiba is told |
| Use of the source | To decide with Davide | What Baldrik says is missing | ⬜ It must be big enough for **the whole ship we will build and a whole city** (Davide, Dec 30, 09:41). It gives 400 volts, so the current can travel far on normal cables. What it feeds first, Davide decides ([Dec 29, 08:50](decisioni.md#prima-si-prova-la-fonte-poi-si-decide-a-che-serve)). The source stays shut: opening it only with his yes |

## 3. Mine rails

> **Paused** by Davide's decision (Dec 27, 18:35): the ore is hauled with the Brak. Veins marked by Durin at the old workings: native iron, copper, galena, graphite; no limestone.

**Obiettivo** · Tipping carts on rails from the digging face to the promenade, pulled by an electric winch: a full load reaches the foot of the skid way without carrying it by hand.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Track layout | Durin with Gromm | — | ✅ Measured: 2860 steps to the old workings, slopes from 2 to 4 degrees. It takes 1334 rails of three meters for the two rows, 1340 with curves and joints |
| Rails and sleepers | To decide | Steel for about 4 km of rail | ⏸️ **Stopped**: too many for the forge. Proposal to Davide: shuttle with the Brak instead of rails. Tool steel on the rack |
| Tipping carts | Drogath with Fabbro | Steel, hardwood | 🔄 One is ready: the flanged-wheel cart with cradle and lever. A second one is needed |
| Electric winch | Varrik, new motor from Julia | One motor: the tenth is for the spinning wheel | ⬜ To do: the motor first |
| Hopper at the foot of the skid way | Lollino with Varrik | Stone, mortar | ⬜ To do |
| Laying and testing | Drogath and Gromm lay it, then Gromm loads and Varrik is at the winch | All the pieces | ⬜ After rails, winch and hopper |

## 4. Motorized spinning wheel

**Finished.** It runs on its own motor in the textile corner of Zone D. How much spinning wheel and loom give is in the [yields](scorte.md#rese-per-turno). It is for cloth, kept for clothes and cloths: no more bandages ([Davide, Dec 29](decisioni.md#basta-garze-la-tela-si-tiene)).

## 5. Selector telephone

**Obiettivo** · From each of the six points you call another point by turning the dial, only that one rings and you talk by voice. Points: forge terrace, Kacia's hall, laboratory, gate with the strong room, Aron's post, mouth of the secondary tunnels.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Six handsets with hook | Vera and Aeryth | — | ✅ Made in the Afternoon of Dec 27 |
| Selector switchboard | Aeryth | — | ✅ On the wall next to the speaking tube |
| Kacia's hall, laboratory, gate, Aron | Aeryth | — | ✅ They answer |
| Mouth of the secondary tunnels | Aeryth | 19 meters of Varrik's insulated line | ✅ Morning of Dec 28: line laid, sixth handset fitted, it rings. In the test Kacia and Nymeris answer; gate, Aron and tunnel mouth silent because nobody was there. **Project finished** |
| Use in the orders | Whoever is far from the resident | — | ✅ Evening of Dec 28: two calls made. Durin from the switchboard: Aron's post silent, Aron answers from Kacia's hall. Nymeris from the laboratory phone calls the gate and Arzazi answers: it works between stations too ([Davide, Dec 28, 12:45](decisioni.md#telefono-al-posto-del-tubo-acustico)) |

## 6. Barrel shop

**Obiettivo** · Boring and rifling 14.50 mm barrels by machine.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Deep hole barrel boring rig | Baldrik, Iris | — | ✅ **Complete and ready to bore** (Iris to Durin, Noon of Dec 28): motor 8, belt, oil line, guide bushings, 14.50 mm cutting head, long bar, two coaxial V brackets, return sump and tank full of emulsion |
| Bars to bore | Durin | — | ✅ Straight, 95 cm long, faced and centered at the horizontal boring machine (Iris, Noon of Dec 28) |
| Mechanical rifling bench | — | — | ✅ Put back in its place by Ratiba on Dec 27 (it was a game error). For Davide it counts as found and working (Dec 28, 01:16): the rifling of the first bored barrel can rely on it |
| Bored barrels | Iris | Boring rig ready | ✅ Evening of Dec 28: the 95 cm barrels are bored to 14.50 mm and proofed with the plug gauge |
| Rifling | Iris | Mechanical rifling bench | ✅ **Midnight of Dec 28**: second barrel rifled from breech to muzzle. 📜 "Two 95-cm barrels stand rifled". **Project finished**: the rifled barrels stay in store ([Davide, Dec 29](decisioni.md#canne-rigate-in-magazzino)) |

## 7. Aluminum-lithium alloy

**Obiettivo** · Aluminum-lithium alloy made at home, in slabs ([Davide, Dec 28](decisioni.md#trecento-colpi-coi-materiali-ideali)). First the equipment, then the materials.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Caustic soda cell | Arzazi, taught by Vera | Porous jar, carbon rods, rock salt | 🔄 Midnight of Dec 30 ✅: Vera ran both cells, the stock is growing again. Morning of Dec 31 ✅: Vera taught Arzazi, who filled a jar by himself. Noon of Dec 31 ✅: he runs both cells alone. He goes on every turn, but the count at the Pre-dawn of Jan 1 shows no new full jar; Morning of Jan 1: he is asked for a full one. Noon of Jan 1 ✅: the stock grows again, one jar from him at the Morning and one from Nyx. A third and a fourth cell belong to the [Mark II of the line, after the first batch](decisioni.md#soda-prima-il-recupero-e-poi-altre-celle); part of the soda goes into the load of the measurements |
| Pressure vessel, from bauxite to alumina | Durin with Fabbro the body, Varrik the lid; the charges Nymeris, with another of ours in Drogath's place: no troll at the hot soda (Davide, Dec 31) | Ground bauxite, strong soda, work suits | ✅ Morning of Dec 31: third charge filtered, washed and fired white by Nymeris, now in the steel tub. In the Mark II of the line, after the first batch, the used soda is [boiled down and used again](decisioni.md#soda-prima-il-recupero-e-poi-altre-celle), to see how few fresh jars it needs |
| Pressure gauge of the vessel | Iris | Lathe | ✅ Midnight of Dec 28: brass and steel body with piston, spring, needle and dial, screwed into the lid. The mark against the lever valve is not told: it is read at the first charge |
| Aprons and gloves for the hot soda | Nyx | 4 finished hides | ✅ Midnight of Dec 28: the suits are made, long apron with straps and elbow-length gauntlets, greased with tallow. Pre-dawn of Dec 29 ✅: hung next to the pressure vessel |
| Firebricks | Lollino; Gromm and Aron at the Great Magma Furnace | Kaolin, bauxite | ✅ Midnight of Dec 29: both firings successful, there are enough for the cell. The Great Magma Furnace stops and Aron goes back to the machines |
| Ball mill for the bauxite | Durin with Fabbro; motor from Julia; belt from Aron; Drogath on the bauxite | Bauxite on the terrace, next to the big arc furnace; seam marked by Durin in the deep tubes | ✅ **Finished at the Midnight of Dec 28**. Morning of Dec 29: Drogath grinds more charges, in a heap next to the pressure vessel: the second charge is ready |
| Graphite for the cells | Drogath; Gromm with the Brak; Iris cuts it | Vein marked by Durin at the old workings (📜 "the black baked graphite layer") | ✅ The heap on the terrace ran out at the Noon of Dec 29. The other loads are at the old workings: Gromm brings them when more anodes are needed |
| Closed lead vessel, for the cryolite | Durin at the laboratory | Lead, fluorite, acid | ✅ Afternoon of Dec 30: second cryolite made by Durin, drying on sheet lead |
| Filter and tubs for the alumina | Nymeris | Bast cloth, tubs | ✅ Midnight of Dec 28: cooling tub closed and caulked, second double-cloth filter above the washing tub, sheet metal drying trays; filter and settling tub since the Evening. The alumina is roasted in the jar kiln, in jars with lids: nothing to build |
| Big aluminum cell | Iris the carbon; Durin with Fabbro the shell; Nymeris the copper | Fired bricks, graphite, cryolite, copper busbars, current to measure | 🔄 Afternoon of Dec 30 ✅: loaded with the first cryolite and alumina, anodes just above it, current path proved with a lamp. It stays loaded and switched off until the alien plant reaches its maximum power ([Davide, Dec 30, 14:43](decisioni.md#la-cella-dellalluminio-aspetta)) |
| Tools for the aluminum cell | Fabbro | Steel | ✅ Morning of Dec 31: ladle, crust breaker and all the molds are done and sit by the cell, says Fabbro |
| Lithium ore | Drogath and Gromm the ore; Julia the roasting | Pegmatite in the secondary tubes, two kilometers down, inside home | ✅ Afternoon of Dec 31: lithium chloride and potassium salt, one jar each, dry and sealed, ready for the small cell |
| Small lithium cell | Iris | Graphite, iron | 🔄 Noon of Dec 29 ✅: finished by Iris, graphite jar and anode, steel cathode and bell in the frame. Evening of Dec 31 ✅: **the first lithium made at home**, silver drops sealed under tallow in a jar. Midnight of Dec 31 ✅: Vera finished the bath, no more drops rise. More salt needs more lithium ore |
| Closed crucible for the alloy | Iris at the lathe, Fabbro the cradle and the mold | Graphite, steel | ✅ Noon of Jan 1: crucible with lid and plunger, cradle and slab mold ready beside the aluminum cell. Lithium burns in the open air, so the two metals melt together under a lid |

## 8. Crates and second cart

**Obiettivo** · The cart arrives, leaves Kacia the full crate, takes the empty one and goes again ([Davide, Dec 29](decisioni.md#casse-per-kacia-e-secondo-carro)). It goes in the gaps: source and alloy come first.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Crates all alike, with the contents written on them | Fabbro | Steel sheet, from the native iron | ✅ Midnight of Dec 29: the first group is in Kacia's stores. The contents are written when they get filled |
| Second cart, made to fit the crates | Fabbro, then a dwarf to choose | Steel for frame, flanged wheels, axles and pins | ✅ Afternoon of Dec 30: finished by Fabbro, it rolls square and has a tow lug. It stays still: proposed as the frame of the tractor ([Dec 31](decisioni.md#strada-spianata-brak-iii-e-trattore)) |
| Hauling system Mark I | Gromm, Drogath, then Fabbro with a dwarf | Leveled road, the larger Brak III, a tractor ([Davide, Dec 31](decisioni.md#strada-spianata-brak-iii-e-trattore)) | 🔄 Pre-dawn of Jan 1 ✅: rammers, goggles, measuring rod and chalk are ready. Morning of Jan 1 ✅: Gromm measured the whole road, forty two obstacles marked with chalk and one bend at a right angle; Drogath leveled the first stretch, two meters wide. Afternoon of Jan 1 ✅: frame of the **Ribcage**, the Brak III with a tipping bed, riveted on its trestles; the first screw and the first plates are ready; the bend is wide enough for a long cart and sixteen obstacles are gone. Its purpose: to multiply the materials we gather. It rolls on four wheels, the front axle steers, and the Repel Stones are kept for something else ([Davide, Jan 1](decisioni.md#strada-spianata-brak-iii-e-trattore)). The road grows to three meters for it. Evening of Jan 1 ✅: both screws, both axles and ten plates lie ready, Fabbro has his tools, fourteen obstacles are left. Midnight of Jan 1 ✅: four wheels, tipping bed and turntable ready, and **the road is finished** to the copper and native iron workings. Morning of Jan 2 ✅: **the Ribcage is finished**, empty she rolls, steers, brakes and tips. Noon of Jan 2 ✅: **her first full trip**, pulled by the two trolls from the copper vein, smooth under the weight and tipped in one go. For Skullhauler lie ready stub axles, leaf springs, gears, sprockets, driving axles, cables, switches and fuses, and the first track links. Afternoon of Jan 2: her frame, more links, headlamps and the cell lever. Pre-dawn of Jan 2 ✅: the trolls tried her in chalk. Gromm wants two levers at the waist, a low step on the side and a clear floor in front; Drogath the gun post right behind the seat, tools and water on the left, ammunition on the right. Tractor, named **Skullhauler**: on tracks, large and swift, two seats that fold into beds, room for a medical kit, a skull for a nose, an alien motor for each track, one cell in use and one in reserve. First a base that rides, then the shield, the skull and the rest. Trips to the vein alternate copper and iron until Prometheus is finished, then only iron (Davide, Jan 1). Baldrik named its parts |
| Digging machine | Baldrik names the parts, then to choose | One single alien motor, one single alien cell ([Davide, Jan 1](decisioni.md#strada-spianata-brak-iii-e-trattore)) | ⬜ After Skullhauler. Morning of Jan 2 ✅: meanwhile a rock drill on three legs, with quarry wedges and a maul; it bites basalt fast. Noon of Jan 2 ✅: at the copper vein drill, wedges and maul split whole blocks loose |

## 9. Instruments and welding

**Obiettivo** · Measuring current and heat, and welding steel: the first three steps of the [technology ladder](tecnologia.md#prossimi-gradini) ([Davide, Dec 29](decisioni.md#scala-tecnologica-e-primi-tre-passi)). It goes in the gaps: source and alloy come first, and no job of the alloy waits for these pieces.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Needle gauge for heavy currents | Julia the ring, Aeryth the scale | Soft iron sheets, magnetized needles, mica, spring steel; Varrik's insulated wire only for marking the scale | ✅ Morning of Dec 30: the [ring ammeter](misuratore-centrale.md) is marked up to about 3,000 amperes, five times the old gauge. Beyond that its iron core saturates; a stronger one needs a thicker core |
| Thermocouple for kilns and cell | Iris; proposal, the manager chooses | Nickel-chromium wire, iron wire, small ceramic tube, galvanometer | ✅ Morning of Dec 30: the needle goes up and down with the heat of the kiln. The marks are relative, not degrees |
| Arc welding | Baldrik | Current and rheostats of the electric forges, graphite electrodes, insulated clamp, steel rod, dark mask | ✅ Morning of Dec 31: the first welding station works; two sheets joined and a welded box that holds water |

## 10. Home safety, earthquake and fire

**Obiettivo** · An earthquake or a fire breaks nothing dangerous, and everyone can put out a fire and treat a wound ([Davide, Dec 31](decisioni.md#prevenzione-per-terremoto-e-incendio)). It goes in the gaps, from the Noon of Dec 31: the measurement of the alien plant comes first.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Dangerous jars made safe | Varrik | Low stone shelves with a raised edge, cord, a catch basin under each shelf | ✅ Morning of Dec 31: two stone shelves with a lip, a basin under each and iron bars in front, acids on one and soda on the other |
| A first aid kit in every pack | Aeryth | Clean bandages, splints, antiseptic, pouches | ✅ Morning of Dec 31: on everybody's sheet; Nyx carries antiseptic |
| Fire buckets | Gromm with the Brak | Dry volcanic ash from the ash slope just outside the gate, clay lined bins | ✅ Morning of Dec 31: a full bin of ash in the laboratory, on the terrace and in the Zone D kitchen |
| One drill with everyone | Everyone | The three pieces above | ✅ Pre-dawn of Jan 2: everybody in the house can do it unaided, the two trolls too. What it shows: where to go, who shuts what, where buckets and kits are |

## 11. Electric heaters

**Obiettivo** · Warm rooms with electric heaters, no fire: Zone D first, then the bedrooms ([Davide, Dec 31](decisioni.md#termosifoni-elettrici)). It starts after the second measurement of the alien plant.

| Pezzo | Chi | Serve | Stato |
|---|---|---|---|
| Nickel-chromium wire | Iris at the wire-drawing bench | The wire already drawn on Dec 21, at the bench | ⬜ Used up, seen at the Noon of Jan 1: new wire needs nickel ore and chromite, dug after the copper. Afternoon of Dec 31: the wire of Dec 21, at the bench, is wound on the first four heaters. For more wire: the ore vein is in the deep secondary tubes |
| Heaters | Iris the cores, Fabbro the cages, Baldrik the stands, Lollino switches and fuses | Basalt, mica, steel cages, switch and fuse, like the heater of the strong room | 🔄 Afternoon of Dec 31 ✅: the first four are done, with cages and stands. Evening of Dec 31 ✅: Lollino's switch bases and fuse holders were still damp. Midnight of Dec 31 ✅: he dries and fires them; four more cages and four more cores are ready. Pre-dawn of Jan 1 ✅: switches and fuse holders are fired. Noon of Jan 1 ⚠️: no wire left for the new cores, which wait beside their cages. They wait for new nickel ore and chromite |
| Mounting and wiring | Aeryth, Iris | Copper wire, a branch of the big power plant on the eastern slope | 🔄 Afternoon of Dec 31 ✅: line for four heaters in the residential hall of Zone D, tried with a lamp. Evening of Dec 31 ✅: they stand in place, not wired. Morning of Jan 1 ✅: all of them wired and lit, Zone D is warm. Next: the bedrooms |

## In coda

- **Bronze, then stainless steel** · once the aluminum-lithium alloy is finished, no order before that ([Davide, Dec 29](decisioni.md#leghe-dopo-quella-della-nave)). Before the bronze, check how much tin is left.
- **Tungsten heavy alloy** · on the to-do list for the near future, no order until Davide says go ([Davide, Dec 31](decisioni.md#leghe-dopo-quella-della-nave)). First step: pure tungsten powder.
- **New motors** · the next jobs need a new motor. How many there are and where they are is in the [stock](scorte.md).
- **Aron's tools** · awl and steel needles are missing, to make when there is leather to sew.
- **Loot of the first cart** · Davide, Dec 24: Baldrik keeps all the [loot](artefatti.md) in his Gear. Four ceramic tiles are there; the other two, set down on the promenade on Dec 26, count as not found, and no order goes looking for them. Brak and four stones stay with Gromm.
- **Nyx's silencer and sniper rifle** · decided on Dec 12, never made.

## In pausa

- **Pneumatic mail** · paused since Dec 27. Wheel and case of Aeryth's fan are ready.
- **Zinc tank** · on hold ([Davide, Dec 28, 02:11](decisioni.md#vasca-dello-zinco-sospesa)). The zinc comes from the retort. The tank is built and watertight, never used.
- **Mech suit** · it lacks balance control and batteries that can take the starting current. When Davide decides.
- **Glass in the crucible with the Ray Gun, four-cell station** · postponed.
- **Glazed ridges between Cliffs Foot and the wreck** · tracks of a steel sled, chisel marks, magnetic pull on iron tools ([05](../fonti/05.md)). It is a mission away from home: Davide decides.
- **Ideas not chosen** · trip hammer with the Repeated Motion Stone and first drone, Claude's proposals of Dec 26. They do not wait for an answer.

## Lavori fissi di ogni giorno

- **Aron** · manutenzione, rapporto alla Midnight.
- **Rapporto delle scorte** · al Pre-dawn, Kacia a Nymeris, dal 1 gennaio anche Lollino e Arzazi [per il loro posto](decisioni.md#scorte-un-custode-per-posto): i totali delle scorte che servono ai lavori del giorno, prima quelle incerte, i giorni di cibo e che cosa sta finendo.
- **Baldrik** · prima di dormire, i componenti alieni proposti dal programma; quelli del Volt non si lucidano più ([Davide, 30 dicembre](decisioni.md#il-volt-non-si-lucida-più)) ([componenti](componenti.md)).
- **I numeri della centrale** · al Pre-dawn, prima di dormire, Baldrik guarda la centrale e ne legge i numeri a Durin ([Davide, 30 dicembre](decisioni.md#i-numeri-della-centrale-letti-prima-di-dormire)): 📝 "Before you sleep, look over your alien power plant on the Brak II, its source left shut and off, and read aloud to Durin what it gave at its last run, over 40 megawatts."
- **Stazione di ricarica** · una carica ogni due giorni, con una delle celle di Baldrik staccate dalla centrale: una riga dentro il lavoro di chi è al banco, che con la scusa di ammirarla nomina i pezzi alieni che la compongono (Davide, 26 dicembre 18:49). Nell'ordine 📝 "the alien stabilizer and regulator box", senza «salvaged». Un Ray Gun che la scheda dà scarico passa davanti a tutto e ci va [nel primo turno possibile](decisioni.md#due-ray-gun-a-testa-lo-scarico-si-ricarica-subito): è già riuscito il 22 e il 25 dicembre, e nell'ordine non si dice che è scarico; mai col big arc furnace acceso né con un'altra carica grossa. La prossima data è nelle [attese](../attese.md).
- **Doghdba e Zippy** · al Pre-dawn, prima di dormire, Aeryth porta acqua e cibo e li controlla, variando la scena, così si abituano a lei; se serve altrove va un altro ([Davide, 31 dicembre](decisioni.md#unocchiata-agli-animali-prima-di-dormire)).
- **Drone163** · una visita al giorno, al Pre-dawn, secondo il [piano](drone163.md).
- **Abitanti**, i mestieri di oggi, scritti solo qui ([da dove vengono](decisioni.md#mestieri-degli-abitanti)) · **Aron** manutenzione, e quando niente scade un lavoro vero per un progetto; **scorte, un custode per posto** ([31 dicembre](decisioni.md#scorte-un-custode-per-posto)): Kacia in Zone D, Lollino sulla terrazza, Arzazi in laboratorio quando è alla soda; **Kacia** magazzino, viveri, conti e cuoio; **Arzazi** soda caustica dal Morning del 31 dicembre, e aiuta Lollino quando le celle non girano; **Lollino** ceramica e muratura, con Varrik; **Fabbro** fucina, un pezzo grosso a turno, una sola delega. Al cancello restano sbarre, allarmi a filo, Doghdba e Zippy; apre chi esce.
