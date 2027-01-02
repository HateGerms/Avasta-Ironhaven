# Ironhaven · Scorte e rese

[Progetti](progetti.md) · [Stato](../stato.md) · [Inventario completo](inventario.md)

Due elenchi per pianificare con i numeri (Davide, 27 dicembre 2026). **Le quantità stanno solo qui** (Davide, 29 dicembre 2026): nei [progetti](progetti.md) non si ripetono, e `pagina.py` non chiude il giro se ne trova una lì. **Le righe sono in inglese**, perché vanno così come sono su [«Atlas Today»](../operativa/pagina.md) (Davide, 29 dicembre 2026); le intestazioni delle colonne restano queste.

- **Una riga per voce, sotto la sua categoria.** Il titolo con `###` è la categoria che si apre sulla pagina: una voce si sposta spostando la riga, una categoria nuova nasce con un titolo nuovo e la sua tabella.
- **«Quanto» è corto**, al massimo 24 caratteri: il numero e che cosa si conta («18 bars», «under 18»). Dove sta e come sta va in «Dettagli», che sulla pagina si legge sotto il nome. Un numero si scrive solo se l'ha detto il racconto o la scheda; altrimenti «unknown».
- **Ciò che è in lavorazione ha «In process»**, col numero se è stato detto («8 in process»): non ce n'è di pronto, ma non è perso, e sulla pagina resta nella sua categoria (Davide, 29 dicembre 2026).
- **0 è solo per una voce finita davvero.** La riga resta al suo posto: sulla pagina passa da sola nel gruppo «Used up», e torna nella categoria quando il numero cambia.
- **La «Fonte»** dice chi l'ha detto e a che turno, col mese («Vera to Kacia, Midnight of Dec 28»): da lì la pagina segna le voci aggiornate all'ultimo turno. Una voce presa dalle schede porta «Gear» nella fonte e si rilegge quando quel Gear cambia.
- **«Alien Tech»** qui tiene solo ciò che è montato: i pezzi alieni uno per uno stanno nel [catalogo dei componenti](componenti.csv), e la pagina li aggiunge da lì.
- **La riga «Shortages»**, sotto i titoli, porta la notte del rapporto dei custodi («**Shortages, Pre-dawn of Dec 30** · …») e si riscrive a ogni Pre-dawn.

Le scorte si aggiornano ogni giorno dal rapporto dei tre [custodi](decisioni.md#scorte-un-custode-per-posto) al Pre-dawn (Kacia, Lollino, Arzazi), e di giorno dai numeri che una cronaca dà da sola. Si conta solo ciò che è pronto da usare ([regola generale](decisioni.md#che-cosa-si-conta-i-materiali-pronti), Davide, 28 dicembre): di ciò che va ancora lavorato si scrive solo se ce n'è o se sta finendo. Le rese dicono quanto rende un turno di un lavoro e si aggiornano ogni volta che una cronaca dà un numero. Negli ordini il lavoro si chiede con «as many as you can», senza conteggio a voce, salvo un numero che decide un turno prima della notte, e mai con un numero che farebbe da tetto. Quanto c'era prima, turno per turno, è nei [registri](../registri/).

## Scorte

**Shortages, Pre-dawn of Jan 2** · copper ingots, heavy cured hides, seasoned firewood and raw combed fiber.

### Metals & Ores

| Voce | Quanto | Dettagli | Fonte | Per cosa |
|---|---|---|---|---|
| Tool steel | 23 bars | Bars and lathe blanks, on the terrace; none in Zone D | Kacia to Nymeris, Pre-dawn of Jan 2 | Tools, selectors |
| Native iron | under 2,000 pounds | Clean chunks by the electric arc forges on the terrace, less what Durin cast into track links | Durin, Noon of Jan 2 | Steel |
| Raw copper | 1 full Ribcage, plus | Rich green ore: a full cart at the loading bay of Zone D, and what is left of 5 loads by the big arc furnace on the terrace | Gromm to Varrik, Noon of Jan 2 | Thick busbars, brass |
| Copper ingots | dozens | On the terrace: dozens poured by Nymeris, plus what Aeryth left of Julia's 32 | Nymeris to Baldrik, Noon of Jan 2 | Cell busbars, wire, brass |
| Nickel-chromium wire | 0 | All used on the first four heaters. New wire needs nickel ore and chromite from the deep secondary tubes | Nymeris to Fabbro, Noon of Jan 1 | Electric heaters |
| Graphite | under 4 cartloads | Kacia counts 4 cartloads between the loading bay and the terrace; twenty four broad plates were cut from it for the test load | Kacia to Nymeris, Pre-dawn of Jan 1 | Aluminum and lithium cells |
| Galena | over 1 load | On the terrace next to the electric forges: 1 load just hauled up plus what is left of the first 2. None left at the old workings | Gromm, Noon of Dec 29 | Lead for the cryolite vessel |
| Ground bauxite | 0 | The heap went into the third charge of the pressure vessel, now filtered | Nymeris, Midnight of Dec 30 | Alumina |
| Lead ingots | 0 | All 10 went into the cryolite vessel | Varrik, Noon of Dec 29 | More vessels, if needed |
| Lithium ore | No crust, no salt left | The two jars of dry salt went into the small cell. The rest of the ore at the vein | Nyx, Evening of Dec 31 | Lithium cell |
| Lithium metal | 1 jar, not weighed | Made at home at the Evening and the Midnight of Dec 31: silver drops sealed under tallow in dry lidded clay jars, on the terrace. The bath is finished | Vera, Midnight of Dec 31 | Aluminum-lithium alloy |
| Aluminum-lithium struts | 4 | On the terrace, on the rack next to the rifled barrels | Varrik, Noon of Dec 29 | Sabots, when Davide reopens them |

### Chemicals

| Voce | Quanto | Dettagli | Fonte | Per cosa |
|---|---|---|---|---|
| Strong sulfuric acid | about 5 jars | On the acid shelf at the laboratory: 4 new ones, boiled down from 6 jars of thin acid, and the one from before | Nyx, Pre-dawn of Jan 1 | Lithium, cryolite |
| Nitric acid | 1 small batch | At the laboratory, according to Kacia. None of our orders asked for it: it probably comes from Gundren, who works on his own chemistry projects (Davide, Dec 29, 02:44) | Kacia to Nymeris, Pre-dawn of Dec 29 | Probably Gundren's; we can use it (Davide, Dec 29) |
| Hydrofluoric acid | 0 | All used in the second cryolite | Durin, Afternoon of Dec 30 | Cryolite |
| Cryolite | 1 pan in process | The second pan, drying on sheet lead at the laboratory; the first is in the aluminum cell | Durin to Nyx, Afternoon of Dec 30 | Aluminum cell |
| Strong caustic soda | 9 jars | On the soda shelf at the laboratory: 7 told by Arzazi, 2 more boiled by Nyx | Nyx, Pre-dawn of Jan 2 | Alumina from bauxite |
| Alumina | under 75 jars | In a lidded steel tub on the terrace: about 45 from before, minus one part in the aluminum cell and one tray in the cryolite, plus the 30 of the third charge | Nymeris to Lollino, Morning of Dec 31 | Aluminum cell |
| Refined saltpeter | under 56 lb | About 26 lb according to Kacia in the Pre-dawn of Dec 28, plus 22 refined that Morning and 8 at Noon; minus Arzazi's powder batches | Kacia and Nymeris, Dec 28 | Powder |
| Raw saltpeter crust | 0 | The last sack was worked at the Noon of Dec 28 | Nymeris, Noon of Dec 28 | Saltpeter |
| Sulfur | not counted | Ground, in clay jars at the laboratory; raw crusts and cakes in Zone D, weight not told (195 lb of clean sulfur on Dec 24) | Arzazi to Nyx, Pre-dawn of Jan 2 | Powder, primers |
| Potash | not counted | Potash lye at the laboratory, amount not told | Arzazi to Nyx, Pre-dawn of Jan 2 | Lithium salt, primers |
| Hypochlorite | 1 flask, 3 small jars | Nymeris carries them full; the rest is in a covered vessel | Nymeris, Midnight of Dec 26 | Antiseptic, primers |

### Ammunition

| Voce | Quanto | Dettagli | Fonte | Per cosa |
|---|---|---|---|---|
| Black powder | 0 | All with Gundren since the Evening of Dec 28: 13 containers, that is 6 jars of fine grained powder, about 18 lb, 1 one-pound jar of coarse powder, 4 vessels of freshly ground powder and the 2 jars from the loading bench. Some are in his pack, the others in a padded crate next to the loading bench | Varrik to Gundren, Evening of Dec 28 | Gundren's (Davide, Dec 28, 13:19); the magazine vault is empty |
| Primer mix | 28 oz | Damp, in a covered basin at the laboratory | Nymeris to Kacia, Midnight of Dec 27 | Primers |
| Loaded copper primers | 167 | Hard and dry, on the loading bench | Julia, Pre-dawn of Dec 28 | First cartridges |
| Brass primer cups with anvil | 64 | In Iris's box | Iris, Midnight of Dec 27 | Cartridges |
| Tungsten penetrators | 36 | In the padded crate, on the loading bench | Iris to Baldrik, Pre-dawn of Dec 28 | Cartridges |
| Armor piercing sabots | 69 | On the loading bench, plus 4 out of size in the bench box | Iris, Pre-dawn of Dec 28 | Ammunition |
| 14.50 mm cases | 64 | Checked and valid | Iris | Ammunition |
| Finished armor piercing cartridges | see who has them | As each sheet gives them: Drogath 40 of 14.50 mm in a pouch, plus 25 in the Gatling magazine; Baldrik 36 of 14.50 mm in a magazine; Aeryth 30 metallic ones in six 5-round clips, plus 15 paper ones; Varrik 8 in a magazine plus 1 in the rifle; Durin 9 in a magazine, shared with Varrik; Nymeris 4. Gromm has the other Gatling, with its 40-round magazine loaded: how many cartridges is not written. There are two Gatlings, one each (sheets of Dec 16, [inventory](inventario.md)). No total, because shared items do not add up | Gear, Midnight of Dec 28 | Defense |
| 14.50 mm barrels | 2 | 95 cm long, bored, proofed with the plug gauge and rifled; oiled and wrapped in oiled cloth, on the rack next to the mechanical rifling bench | Iris, Pre-dawn of Dec 29 | In store, not used for now |
| Aluminum-lithium rifle stands | 5 | Finished pieces, not material | Varrik's Gear, Pre-dawn of Dec 29 | Rifles |

### Food, Hides & Cloth

| Voce | Quanto | Dettagli | Fonte | Per cosa |
|---|---|---|---|---|
| Food supplies | about 20 days | Sealed packs and dried cakes, plus the salted meat in the cold cell | Kacia to Nymeris, Pre-dawn of Jan 2 | Everyone |
| Giant boar | not weighed | Butchered: salted meat in the Frozen Ember cell; fat in the tallow cauldron; hide fleshed and in the tannin bath since the Evening of Dec 28. Weights not told | Vera, Afternoon of Dec 28; Nyx, Evening of Dec 28 | Food, pemmican, leather, sinew |
| Pemmican | not counted | New cakes from the boar fat, pressed and in the pantry; number not told | Kacia to Vera, Midnight of Dec 28 | Food |
| Finished hides | 3, 4 in process | 3 supple hides at the leather workshop, one went into Doghdba's harness; 2 goat hides on frames and 2 thick giant boar hides in the tannin since the last count | Aeryth, Morning of Jan 2 | Leather, protective gear |
| Sinew thread and cord | 4 coils | Sinew, with Kacia in Zone D | Kacia to Nymeris, Pre-dawn of Jan 2 | Sewing leather, lashings |
| Hot soda work suits | 2 | Long apron with straps and elbow-length gauntlets, greased with tallow, hanging next to the pressure vessel on the terrace | Nyx, Pre-dawn of Dec 29 | Pressure vessel |
| Hibiscus bundles | 0 | All the fiber is spun into thread | Kacia to Vera, Midnight of Dec 30 | Bast fiber, thread, cloth |
| Bast thread | a few skeins | Hibiscus thread, Zone D; Kacia is weaving it | Kacia to Nymeris, Pre-dawn of Jan 2 | Cloth for clothes |
| Bast cloth | a few yards | Plain cloth, woven on the loom | Kacia to Nymeris, Pre-dawn of Jan 2 | Clothes and cloths, never bandages |
| Clean bandages | 66 | Rolled | Kacia to Nymeris, Pre-dawn of Dec 30 | Infirmary |

### Building & Fuel

| Voce | Quanto | Dettagli | Fonte | Per cosa |
|---|---|---|---|---|
| Firebricks | 0 | 178 laid in the cell, walls complete | Iris, Morning of Dec 30 | Aluminum cell, which needs 152 (Durin) |
| Jars with lids | 30 | Fired, on the shelf by the kiln on the terrace; the two filled by Nyx came from the laboratory | Lollino to Iris, Pre-dawn of Jan 2 | Soda, acid, roasting the alumina |
| Switch bases and fuse holders | 4 and 4 | Ceramic, on the terrace, ready for Skullhauler | Lollino to Iris, Pre-dawn of Jan 2 | Switches and fuses |
| Matching steel crates | 8 | Empty, in Kacia's stores in Zone D | Gromm, Midnight of Dec 29 | Swapping full for empty with Kacia |
| Dry firewood | 1 cart | A full Brak cart, next to the pantry and the hearth | Gromm to Kacia, Noon of Dec 28 | Hearth, kitchen |
| Charcoal | unknown | The reserves are running out | Kacia to Nymeris, Pre-dawn of Dec 28 | Powder |

### Parts & Electrics

| Voce | Quanto | Dettagli | Fonte | Per cosa |
|---|---|---|---|---|
| Electric motors | 14 | All finished: the fourteenth is at Julia's workbench in Zone D, free; the twelfth is on the ball mill; the thirteenth drives the hood fan; the eleventh drives the fan of Prometheus | Julia, Afternoon of Jan 1 | Machines, testing the source |
| Insulated copper wire | partly used | Varrik's spools | Varrik's Gear | Telephone, motors |
| Insulated telephone line | 46 m | 65 new meters minus the 19 laid in the Morning of Dec 28 | Aeryth, Morning of Dec 28 | Telephone, finished |
| Graphite parts for the cell | 9 anodes, 3 slabs | The anodes hang from the frame, the 3 cathode slabs are bolted to the cell floor | Iris, Midnight of Dec 29 | Aluminum cell |
| Steel balls for the mill | 22 | Tempered | Durin, Midnight of Dec 28 | Ball mill |

### Alien Tech

| Voce | Quanto | Dettagli | Fonte | Per cosa |
|---|---|---|---|---|
| Alien power plant | 1, on the Brak II | 1 active cell and 1 auxiliary cell, 2 cores, thick busbars with micro-YBCO mesh, relay assembly and power distribution control unit in place of the tin fuses, alien sensor panel as gauge, pump, tank and fan. It stands in Baldrik's workshop on the terrace, shut and off, closed water loop aboard with pipes on every busbar, output cables back on, bar ammeter and voltmeter mounted. Thermal pump and two hand valves aboard. On the Central Promenade Julia's load, twenty four graphite plates in a steel tank | Baldrik, Noon of Jan 1 | Nearly 15 megawatts measured, 400 volts; more to come |

## Rese per turno

### Digging & Hauling

| Lavoro | Resa | Fonte |
|---|---|---|
| Troll digging alone | about 3200 lb | November benchmarks |
| Troll shuttling with a cart | 4800-5600 lb | November benchmarks, King's cart |
| Native iron, Drogath digs and Gromm hauls with the Brak | 2 Brak loads per turn, two kilometers away | Morning of Dec 27 |
| Native iron, Gromm alone with the Brak | over 2,000 pounds in one turn, up to the terrace | Morning of Jan 2 |
| Copper, Drogath digs and Gromm hauls with the Brak | 3 loads dug; 2 brought to the loading bay after moving the shield | Morning of Dec 28 |
| Copper, Drogath digs and Gromm hauls with the Brak | 2 loads per turn, all the way up to the terrace | Afternoon of Dec 31 |
| Copper, both trolls with the Ribcage, rock drill and wedges | 1 full cart in one turn, loads not told | Noon of Jan 2 |
| Graphite, Drogath alone | 4 loads in one turn | Noon of Dec 28 |
| Galena, Drogath alone | 3 loads in one turn | Afternoon of Dec 28 |
| Galena, Drogath loads and Gromm hauls with the Brak | 2 loads per turn, two kilometers away, with Drogath's return trip | Evening of Dec 28 |
| Ore, Gromm alone with the Brak | 2 loads up the skid way and 2 trips two kilometers away, loading by himself | Midnight of Dec 28 |
| Walk from Ironhaven to the edge of Cliffs Foot | one hour and three quarters on foot | November benchmarks |

### Metals & Ores

| Lavoro | Resa | Fonte |
|---|---|---|
| Sheet metal at the trip hammer, one dwarf with three trolls | 300-500 lb | November benchmarks |
| Lead from galena, Fabbro in the crucibles | 10 ingots in one turn | Morning of Dec 29 |
| Copper from malachite, Nymeris at the big arc furnace | 28 ingots in one turn | Noon of Dec 29 |
| Copper from malachite, Varrik at the big arc furnace | 32 ingots and 12 switches forged in one turn, from 1 load | Noon of Dec 30 |
| Copper from malachite, Nymeris at the electric arc forges | 18 ingots in one turn | Evening of Dec 30 |
| Copper from malachite, Nyx at the big arc furnace | 18 ingots from 4 charges in one turn; the charge with ground graphite is cleaner but slower | Afternoon of Jan 1 |
| Copper from malachite, Julia at the electric arc forges | 32 ingots in one turn | Morning of Jan 2 |
| Steel from native iron, Durin at the arc forges and the rolling mill | 4 broad plates and 6 long flat bars in one turn | Afternoon of Jan 1 |
| Steel from native iron, Nyx at the arc forges and the rolling mill | 6 broad plates in one turn, hauling up two loads of iron with Gromm | Evening of Jan 1 |
| Copper bars, Drogath at the rolling mill | 2 bars of 3 meters from 10 ingots in one turn | Evening of Dec 30 |
| Lithium in the electric kiln, Julia | one batch of 15 jars roasted and a second one started in one turn | Evening of Dec 29 |
| Lithium ore at the ball mill, Drogath | a heap 📜 "massive" of powder in one turn, together with opening the pressure vessel; weight not told | Afternoon of Dec 29 |
| Ball mill, Durin | one charge of bauxite ground fine in the same turn as the assembly | Midnight of Dec 28 |

### Chemicals

| Lavoro | Resa | Fonte |
|---|---|---|
| Saltpeter, Nymeris | one load of crust refined per turn | Afternoon and Evening of Dec 26 |
| Saltpeter crust, Nyx at the pools | 4 sacks, about 130 lb | Pre-dawn of Dec 27 |
| Saltpeter, Nymeris on the single-fire plate | about 65 lb of crust per turn, in two boils | Morning of Dec 27 |
| Saltpeter, Nymeris | 22 lb refined from about 70 of crust | Morning of Dec 28 |
| Saltpeter, Nymeris | 8 lb refined from 25 of crust | Noon of Dec 28 |
| Antiseptic, Nymeris at the cell | four full vessels in one turn | Midnight of Dec 26 |
| Caustic soda, Julia at the cell | 3 diluted jars in almost three hours | Morning of Dec 28 |
| Strong caustic soda, Julia | 1 jar and a half from 4 jars of diluted soda; the cell gives about 1 diluted jar per turn while boiling | Noon of Dec 28 |
| Strong caustic soda, Julia with two cells | from 1 jar and a half to 3 jars in one turn, while building the second cell | Afternoon of Dec 28 |
| Strong caustic soda, Julia and Vera with two cells | from 3 to 5 jars in one turn, with the lesson | Evening of Dec 28 |
| Strong caustic soda, Vera alone with two cells | from 5 to 6 jars in one turn | Midnight of Dec 28 |
| Strong caustic soda, Vera alone with two cells | 2 jars in one turn | Morning of Dec 29 |
| Strong caustic soda, Vera alone with two cells | 3 jars in one turn | Noon of Dec 29 |
| Strong acid, Nymeris | 2 jars and a half from 7 diluted jars, in two and a half hours of boiling | Afternoon of Dec 28 |
| Strong acid, Nyx on the hotplate | 3 jars in one turn | Midnight of Dec 29 |
| Strong caustic soda, Vera alone with two cells | 2 jars in one turn | Midnight of Dec 29 |
| Alumina, Nymeris in the electric kiln | 30 jars fired in one turn, in two loads | Midnight of Dec 29 |
| Alumina, Nymeris in the electric kiln | 30 jars fired in one turn, in two loads | Morning of Dec 31 |
| Strong caustic soda, Vera alone with two cells | 2 jars in one turn | Noon of Dec 30 |
| Strong caustic soda, Vera alone with two cells | 2 jars in one turn | Midnight of Dec 30 |
| Lithium crust, Nyx on the hotplate with strong acid | 3 jars from four bakes in one turn | Midnight of Dec 30 |
| Lithium salt, Nyx from the grey crust | 1 jar from 3 jars of crust in one turn | Pre-dawn of Dec 31 |
| Lithium chloride, Nyx with fresh acid from rock salt | 1 jar from 1 jar and a half of salt in one turn | Noon of Dec 31 |
| Potassium salt, Nyx from acid and pearlash | 1 jar in one turn | Afternoon of Dec 31 |
| Strong caustic soda, Arzazi while Vera teaches him | 1 jar in one turn | Morning of Dec 31 |
| Strong caustic soda, Arzazi alone with two cells | 1 jar in one turn | Morning of Jan 1 |
| Strong caustic soda, Nyx boiling the lye of Arzazi's cells | 1 jar in one turn | Noon of Jan 1 |
| Strong caustic soda, Nyx boiling the lye of Arzazi's cells at night | 2 jars in one turn | Pre-dawn of Jan 2 |
| Thin sulfuric acid, Nyx with Arzazi at the lead chamber | 3 jars in one turn | Noon of Dec 30 |
| Thin sulfuric acid, Nyx alone at the lead chamber | 6 jars in one turn | Midnight of Dec 31 |
| Strong sulfuric acid, Nyx on the hot plate | 4 jars from 6 of thin acid in one turn | Pre-dawn of Jan 1 |

### Ammunition

| Lavoro | Resa | Fonte |
|---|---|---|
| Sabots, Iris at the bench with Lollino | six in one turn | Midnight of Dec 25 |
| Sabots, Iris with Fabbro's blanks | 15 good and 2 rejects per turn | Morning of Dec 27 |
| Powder, Arzazi with Julia | one 4 lb charge in the training turn | Morning of Dec 27 |
| Cases, one person at the press | about 150 | November benchmarks |
| Armor piercing bullets, Kacia | about 100 | November benchmarks |
| Cartridges loaded, Nymeris | about 100 in half a turn | November benchmarks |
| Tungsten penetrators, Iris at the lathe | 5-7 | Dec 21-22 |
| Primer mix, Nymeris | 28 oz from 16 of chlorate | Midnight of Dec 27 |
| Barrels bored, Iris at the boring rig | one barrel and a half per turn, plus the plug gauge | Afternoon of Dec 28 |
| Barrels, Iris | half a boring and one full rifling in one turn | Evening of Dec 28 |
| Barrel and pressure gauge, Iris | one full rifling and one gauge fitted in one turn | Midnight of Dec 28 |

### Food, Hides & Cloth

| Lavoro | Resa | Fonte |
|---|---|---|
| Big game hunt, Nyx and Gromm | one giant boar and one cart of dry firewood in one turn, 1.2 kilometers away | Noon of Dec 28 |
| Hides, Nyx at the tannery | one thick hide fleshed and 4 dry hides softened in one turn | Evening of Dec 28 |
| Leather work suits, Nyx | 2 suits from 4 hides in one turn | Midnight of Dec 28 |
| Hibiscus fiber, Nyx and Gromm with the Brak | 14 bundles from 7 thickets in one turn, 1.2 kilometers away | Afternoon of Dec 28 |
| Bast thread, Vera or Nyx at the motorized spinning wheel | 6-8 skeins | Evening and Midnight of Dec 27 |
| Bast thread, Kacia at the motorized spinning wheel | 9.5 lb of fiber in two turns | Evening and Midnight of Dec 30 |
| Bast cloth, Vera at the loom | 5 arm lengths from 6 skeins | Midnight of Dec 27 |
| Bast cloth, Vera at the loom | 7 arm lengths from 8 skeins | Noon of Dec 28 |

### Building & Fuel

| Lavoro | Resa | Fonte |
|---|---|---|
| Jars with lids, Vera with Lollino | 7 per turn | Morning of Dec 27 |
| Firebricks, Lollino | 18 per turn | Noon of Dec 28 |
| Firebricks, Lollino | 20 per turn | Afternoon of Dec 28 |
| Firebricks, Lollino and Arzazi together | 30 pressed per turn | Noon of Dec 29 |
| Bricks at the Great Magma Furnace | 80 good out of 84 in one firing, twice in a row | Midnight of Dec 29 |
| Steel crates, Fabbro | 8 in two turns | Evening of Dec 29 |

### Parts & Electrics

| Lavoro | Resa | Fonte |
|---|---|---|
| Coated wire, Julia | about 150 meters | November benchmarks |
| Insulated telephone line, Varrik | 65-75 meters | Noon to Midnight of Dec 27 |
| Heavy cables, Varrik | 20 meters stranded with lugs plus the knife switch in one turn | Afternoon of Dec 28 |
| Wiring of the source, three people | cables, switch, panel, gauge and a test of 4 interlocks in one turn | Evening of Dec 28 |
| Electric motor, Julia | two turns: winding and varnish, then assembly; she carries on more than one in parallel | December, motors from the seventh to the ninth |
| Balls for the mill, Fabbro | 22 forged and tempered in one turn | Midnight of Dec 28 |
| Graphite, Iris at the lathe | 5 anodes with their rod and 3 cathode slabs in one turn | Morning of Dec 29 |
