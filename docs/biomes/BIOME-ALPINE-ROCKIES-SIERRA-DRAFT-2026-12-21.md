# Alpine & High-Mountain Regional Field Supplement
**iSurvive · North America Biome #4 (Alpine / High-Mountain — Colorado Front Range & San Juans, Tetons / Northern Rockies, High Sierra)**
Draft v0.1 · 2026-12-21 · License of this text: Apache-2.0 (original paraphrase; all facts from sources listed in Section 7)

> ## NOT MEDICAL ADVICE — NON-CLINICAL FIELD OPERATIONS SUPPLEMENT ONLY
> This supplement covers terrain, weather, water-source mechanics, shelter and gear mechanics, fire and stove logistics, navigation, and radio. It contains no first-aid, medical, clinical, or treatment guidance. For any injury or illness, call 911 or your local emergency number and follow a qualified professional.
> **DRAFT — not cleared to ship.** Sir's clinical last-look is required before any publish (house rule), even though this draft carries no clinical content.

**Tags** (every line carries one):
- **[V]** = read on a US federal page (or the federal-partner site named in Section 7) on 2026-12-21; ID maps to Section 7.
- **[V-x]** = seen only in a search-result excerpt of a federal page; the page fetch failed or was not made. Re-verify before ship.
- **[C]** = computed by us from official federal data or standard physical constants (method in Section 7).
- **[E]** = editorial field mechanics, no federal source found. Hypothesis until field-tested.
- **[M]** = depends on your device maker's manual.

---

## 1. Biome profile & hazards

**Where "alpine" starts**
- Rocky Mountain NP: the tundra zone starts at about 11,000-11,500 ft depending on exposure; about one third of the park is above the tree limit. [V S14]
- Trail Ridge Road runs 11 miles above treeline (near 11,500 ft) to a high point of 12,183 ft. [V S13]

**Temperature drop with height (lapse rate)**
- The NASA troposphere model gives T = 15.04 - 0.00649 x h (h in metres, T in °C), i.e. 6.49 °C per km. [V S27]
- In field units that is about **3.56 °F per 1,000 ft**. [C S27]
- Example: Denver (5,280 ft) to RMNP treeline (11,500 ft) is a standard-atmosphere drop of about **22 °F**; to a 14,000-ft summit, about **31 °F**. Real days vary with inversions and storms, so this is a planning floor. [C S27]

**Weather swings**
- NPS RMNP: a bright, sunny day can turn windy and wet "within a matter of minutes", with high winds and driving rain or snow. [V S11]

**Afternoon lightning and ridgeline exposure**
- RMNP lightning flashes are common from June through September. [V S10]
- Thunder is audible to about 10 miles, and lightning can strike outward about 10 miles from a storm; if you hear thunder you are likely within striking distance. [V S10]
- NPS RMNP ranks places on a 0-10 scale (0 = worst):
  - 0: the top of the tallest peak in the area above treeline.
  - 1: near a summit but below other peaks; a wide-open slope above treeline; a cave or rock shelter on a mountainside; the windward side of a mountain.
  - 2: a dry gully while descending.
  - 3: ditches below treeline; the base of a cluster of low trees below treeline.
  - 10: inside a vehicle or building. [V S10]
- Timing guidance: start early and plan to be below treeline or in shelter before a storm; if caught above treeline, get away from summits and isolated trees and rocks, avoid small cave entrances and overhangs, and crouch on your heels. [V S11]

**Avalanche terrain**
- Avalanche.org (a partnership of the American Avalanche Association and the US Forest Service National Avalanche Center): most slab avalanches start where the steepest part of a slope is **30°-50°**; slopes under 30° rarely release; slopes over 50° mostly shed small loose snow. [V S18, S19]
- A Swiss dataset of over 1,000 avalanches: 96% released between 30° and 50°, most between **34° and 45°**. [V S18]
- Starting zone and path: the slide starts steep and then runs over lower-angled ground, so the flat valley floor beneath a steep slope is still in the path. [V S18]
- Terrain traps (gullies, creek beds, depressions, trees that stop debris) make a slide deeper to bury in; cornices overhang lee edges of ridges and break off under weight. [E for the trap list; cornice warning V S11]
- NPS RMNP: stay back from steep snow slopes and cornices; avalanche danger is often high; ask a ranger about current potential. [V S11]
- USFS: check the avalanche forecast, take a certified course, never go alone, and carry a transceiver, probe and shovel (everyone in the party). [V S20]

**Whiteout and wind chill**
- The NWS wind chill index describes heat loss from exposed skin; it does not make inanimate objects (water pipes, radiators) colder than the air temperature. [V S22, S23]
- Standard NWS 2001 formula: WCT = 35.74 + 0.6215T - 35.75V^0.16 + 0.4275T·V^0.16 (T in °F, V in mph). [C S23; formula as published by NWS, not re-read on a page today]
- Worked cases: 20 °F with 10 mph = about 9 °F; 20 °F with 30 mph = about 1 °F; 0 °F with 40 mph = about -29 °F; -10 °F with 40 mph = about -43 °F. [C]

**UV intensity**
- The NWS UV Index adjusts for ground elevation: UV intensity rises about **6% per kilometre** of elevation. [V S25]
- At 3,500 m (about 11,500 ft) that is about **21% more** than sea level; at 4,000 m, about 24%. [C S25]
- EPA: the sun's rays are strongest between 10 a.m. and 4 p.m., "even in winter and especially at higher altitudes". [V S26]

---

## 2. Water sourcing & purification mechanics

**Boil rules: both federal cutoffs matter**
- CDC: bring clear water to a rolling boil for 1 minute; **above 6,500 ft, boil for 3 minutes**. [V S29]
- NPS: below 6,500 ft, 1-minute rolling boil; over 6,500 ft, 3-minute rolling boil. [V S31]
- EPA: at least one minute; **above 5,000 ft (1,000 m), boil for three minutes**. [V S30]
- Both rules apply here: nearly every alpine camp sits above both cutoffs (Yosemite's wilderness fire limit alone is 9,600 ft). Use **3 minutes of rolling boil at any alpine camp**. [V S29-S31; application E]
- CDC: boiling is the best option; filtering and then disinfecting the filtered water is next best. [V S29]

**Why boiling gets harder with height**
- Standard-atmosphere boiling points (computed from the NASA pressure curve and the Clausius-Clapeyron relation): [C S27]

| Elevation | Pressure | Water boils at |
|---|---|---|
| 0 ft | 101 kPa | 212.0 °F |
| 5,000 ft | 84 kPa | 202.8 °F |
| 6,500 ft | 80 kPa | 200.0 °F |
| 9,600 ft | 71 kPa | 194.2 °F |
| 11,500 ft | 66 kPa | 190.6 °F |
| 14,000 ft | 60 kPa | 185.9 °F |

- The pot reaches a "rolling boil" at a lower temperature, so the cutoffs add time rather than relying on temperature alone. The 3-minute rule is the federal answer to that; do not shorten it because the water "looks boiled". [E on interpretation; numbers C]

**Snow as a water source: fuel mechanics**
- Melting 1 kg of snow-ice at 0 °C and bringing it to a boil takes about 752 kJ (334 kJ to melt + 418 kJ to heat 100 °C). Heating 1 kg of liquid water from 0 °C to boiling takes about 418 kJ. Melt-from-ice needs about **1.8x the fuel** of starting from liquid water; colder snow adds a little more. [C; standard constants 334 kJ/kg and 4.186 kJ/kg·°C]
- Prime the pot: put an inch of liquid water in the pot before adding snow; dry snow on a bare hot pot bottom can scorch, leave a burnt taste, and melt slowly because air pockets insulate. Add snow in small amounts. [E]
- A shovel doubles as a snow-melting tool and a tent-platform leveler (USFS lists both uses). [V S20]

**Source choice**
- NPS: collect water from moving water, preferably on higher ground near the source, away from campsites and animal grazing areas. [V S31]
- EPA: for cloudy water, let it settle and strain through a clean cloth, paper towel or coffee filter before boiling. [V S30]
- Glacial streams carry fine rock flour that clogs filters. Pre-settle in a bottle or strain through cloth first. Alpine tarns (small lakes) are still open water; treat them the same. [E]

**Frozen-filter failure modes** [E / M]
- Hollow-fiber filters can crack internally when water inside freezes; the damage is invisible and the filter then passes particles. [E]

---

## 3. Alpine shelter, wind-load & snow-camp mechanics (gear and site only)

**Site selection**
- Stay out of avalanche runout zones, below cornices, and off exposed lightning ridges. The 30-50° starting zone is above you; the flat run-out below a steep slope is still part of the path (Section 1). [V S18]
- Yosemite wilderness: camp on durable surfaces such as rock, sand, dirt or snow, not on vegetation or meadows; do not build rock walls, new fire rings, furniture or trenches. Check each unit's wilderness rules before digging or stacking rock; a wind wall of snow is not a rock wall, but the local rule is the authority. [V S15]

**Wind load**
- Wind pressure goes with the square of speed: q = ½ρv². Doubling wind speed from 30 to 60 mph quadruples the load on a shelter. [C]
- At 11,500 ft air is about 30% thinner than at sea level (0.86 vs 1.23 kg/m³), so the same wind pushes about 30% less per mph than at the coast. Alpine winds are still stronger, and wind load is dominated by speed. At 60 mph that is about 310 Pa at 11,500 ft versus 440 Pa at sea level. [C S27]
- Field rule: choose a low, rock-backed or tree-backed spot with the entrance facing away from the prevailing wind; use all guylines; add extra anchor points before the wind arrives. [E]

**Snow-camp mechanics** [E / M]
- Wind wall: a wall of stacked snow blocks or a dug-in platform reduces the wind on the tent. Make it at least as tall as the tent walls and set it upwind with a gap so drift does not bury the tent. [E]
- Platform: pack and level snow with a shovel; let it settle (sinter) 30 minutes or more before pitching, so the tent does not sag into a pit. USFS lists tent-platform leveling as a shovel use. [V S20; timing E]
- Anchors: stakes pull out of snow. Use deadman anchors (a stick, stuff-sack of snow, or ice axe buried horizontally), and guy lines tied off to buried gear. Stamp snow around each deadman and let it freeze in. [E]
- Ground insulation on snow or frozen talus: heat loss to the ground is faster than to the air. Stack two pads, closed-cell below, inflatable above; a higher R-value pad (check the maker's number) beats a thicker bag. [E / M]

---

## 4. Treeline & above-treeline firecraft / stove mechanics

**Above treeline there is no fuel**
- By definition, the tundra zone is above where trees grow; there is no standing deadwood. Small tundra plants are fragile and slow to recover. [V S14]

**Fire rules by unit (all subject to temporary restrictions; re-check on trip day)**

| Unit | Rule | Source |
|---|---|---|
| Rocky Mountain NP | Stage 1 restrictions are "always in place": campfires prohibited throughout the park except in designated rings in picnic areas and frontcountry campgrounds. | V S12 |
| Rocky Mountain NP (2026) | Stage 2 full fire ban announced June 29, 2026 (all campfires, including charcoal). | V-x S36b |
| Yosemite wilderness | Campfires only in existing rings below **9,600 ft**, 100 ft from water and trail; no new rings; attended always; dead and downed wood that fits in the ring. | V S15 |
| Kings Canyon NP | No campfires above **10,000 ft**. | V S17 |
| Sequoia NP | West of the Great Western Divide, none above **9,000 ft**; east of it, none above **10,000 ft**. Also prohibited at Pinto Lake, Summit Lake Basin, Hamilton Lakes Basin, Dillonwood, and Mineral King Valley above the ranger station. | V S17 |
| Inyo NF, Ansel Adams / John Muir Wilderness | Forest order 05-04-50-25-04 (June 10, 2025 through June 10, 2027): no fire above 10,000 ft north of the Mt. Emerson / Mt. Humphreys ridgeline, none above 10,400 ft south of it, and none in the areas of Exhibits A and E-S. Exhibit maps decide the lines. Permit holders may use a gas, jellied-petroleum or pressurized-liquid-fuel stove or lantern. | V SV3 |
| Grand Teton NP | Campfires only within the fire rings in campgrounds and at some, not all, backcountry campsites; always attended and cold to the touch before you leave (NPS page updated Nov 10, 2026, fire danger Low that day). Whether Stage 1 restrictions applied from July 22, 2026 is still V-x S38 and is not on the NPS page. | V SV4 (rule); V-x S38 (July 2026 stage) |

- SEKI: campfire restrictions also apply to wood-burning camp stoves (for example "Biolite" or "zip" types). A twig-burning stove is a fire in the eyes of the rule. [V S17]

**Canister-stove cold behaviour** [C / E / M]
- A canister stove runs on vapour pressure above the liquid. When the canister is cold, the liquid cools further as it boils off, pressure drops, and flame weakens. [E]
- Boiling points: propane about -42 °C, isobutane about -12 °C, n-butane about -1 °C (standard chemistry constants). Isobutane/propane blends keep working to about -10 °C, but flow falls well before then; pure n-butane fails near freezing. [C]
- Keep the canister warm: inside a jacket or the sleeping bag before cooking, on a foam pad (never on bare snow) during the cook, and warmed gently with your hands; never heat a canister with a flame. [E]
- Inverted-canister (liquid-feed) or remote-canister designs feed liquid to a pre-heated tube and are built for cold; check your stove's manual for whether inverting is allowed. [M]
- Liquid-fuel (white gas) stoves do not depend on canister vapour pressure and are the usual winter and high-altitude choice; they need priming and carry spill risk. [E / M]

**Ventilation and wind screens (equipment only)**
- CPSC: do not use portable heaters or lanterns while sleeping in enclosed areas such as tents, campers and vehicles; this is "especially important at high altitudes, where the risk of carbon monoxide poisoning is increased". The page also warns against stoves inside tents, campers and vehicles. [V S32]
- Cook in the open or in a vestibule with the door fully open and a second opening; never run a stove inside a closed tent. A battery CO alarm sized for travel is a gear item; read its manual. [E / M]

---

## 5. Alpine topo navigation & wayfinding

**Maps**
- USGS US Topo maps keep the traditional 7.5-minute, 1:24,000-scale quadrangle extent. [V S36]
- The north-arrow diagram at the bottom of a quad shows true north, grid north and magnetic north. Some very old maps lack it, and declination on old maps may be out of date. [V S35]
- Current map declination values come from NOAA's geophysical data. Always use today's value from our table or a calculator, not a printed value from years ago. [V S35; recommendation E]

**Slope angle from contour lines**
- Slope = arctan(contour interval ÷ horizontal distance between lines). [C]
- On a 1:24,000 map, 1 mm on the page is 24 m (79 ft) on the ground. [C]
- For a **40-ft contour interval** (check your map margin; intervals vary) the line spacing for each angle: [C]

| Slope | Ground spacing between lines | Spacing on a 1:24,000 map |
|---|---|---|
| 25° | 86 ft | 1.1 mm |
| 30° | 69 ft | 0.9 mm |
| 34° | 59 ft | 0.75 mm |
| 45° | 40 ft | 0.5 mm |
| 50° | 34 ft | 0.4 mm |

- Practical reading: lines closer than about 1 mm apart on a 40-ft map mean slope over 30°, the start of avalanche terrain (Section 1). Treat that as a rule for terrain recognition only; it is not a snow-stability judgement. [C; use E]

**WMM2025 declinations (our computation, valid 2026-12-21)** [C WMM]
Positive = **east**. Magnetic north lies east of true north.

| Place | Declination (2026.97) | Drift per year |
|---|---|---|
| Denver CO | **7.48° E** | -0.08° |
| Boulder CO | **7.65° E** | -0.08° |
| Estes Park CO (RMNP) | 7.81° E | -0.08° |
| Silverton CO (San Juans) | 8.55° E | -0.08° |
| Grand Junction CO | 9.09° E | -0.08° |
| Jackson WY (Tetons) | **10.64° E** | -0.09° |
| Bozeman MT | **11.09° E** | -0.10° |
| Salt Lake City UT | **10.67° E** | -0.09° |
| Reno NV | 12.70° E | -0.09° |
| Bishop CA | **11.98° E** | -0.09° |
| Mammoth Lakes CA | 12.16° E | -0.09° |
| Tuolumne Meadows CA (Yosemite) | 12.28° E | -0.09° |
| Whitney Portal CA | 11.80° E | -0.08° |

- Method: NOAA WMM2025 coefficients, standard spherical-harmonic field, our script tools/wmm/wmm_alpine_check.py; validated against all 12 NOAA test values in the model package (all match). Coordinates and elevations are approximate; declination barely changes with elevation. [C WMM]
- All of these are **east**. Converting a map (true) bearing to a compass (magnetic) bearing: **subtract** the declination. Example at Denver: true 100° becomes about 92.5° on the compass. Compass to map: **add**. Memory aid: "East is least". [C]
- Error size: a 10° mistake is about 176 m per km off course (tan 10° = 0.176); a 12.7° mistake, about 225 m per km. A sign error doubles it, so a wrong-way correction at Reno costs about 25°. [C]

**Whiteout compass-and-altimeter**
- In poor visibility, take a bearing to the next map feature, hold the compass level, walk it, count paces or time, and stop at each decision point. A partner walking 30-50 m ahead along the bearing can be kept in sight; correct their line, then walk to them. [E]
- A barometric altimeter reads pressure. At 11,500 ft, 1 kPa (10 hPa) of pressure change is about 118 m of height, so a normal weather change of a few hPa can look like tens of metres of drift. [C S27]
- Recalibrate to a map elevation at every known benchmark (trail junction, lake, pass) and treat a falling-pressure storm as a source of apparent climbing. [E]

**False summits and cornices**
- Cornices form on the lee (downwind) side of a ridge, overhang past the visible edge, and break from the ridge side. Stay back from edges (NPS RMNP warns the same). [V S11; mechanics E]

---

## 6. Regional offline comms

**NOAA Weather Radio (NWR)**
- NWR broadcasts continuous NWS warnings, watches and forecasts 24/7, including wildfire and hazardous-materials information; look for tone alert, SAME county coding and battery backup. [V S1]
- Colorado AM/FM relays along the I-70 corridor carry the NWR audio, but tone alarm and SAME do **not** work on AM/FM. [V S3]

| Area | Transmitter | MHz | Source |
|---|---|---|---|
| Denver / Boulder / Front Range | Denver (KEC76) | **162.550** | V S1 |
| Summit / I-70 high country | Dillon (WNG737) | 162.400 | V S1 |
| Western Colorado | Grand Junction (WXM55) | **162.550** | V S1 |
| San Juans / Southwest | Montrose 162.450; Durango 162.425 | | V S1 |
| Central Rockies | Eagle 162.450; Glenwood Springs 162.500; Steamboat Springs 162.525 | | V S1 |
| Salt Lake City | Salt Lake City (KEC78, Bacchus) | **162.550** | V SV1 (live NWS data 2026-12-21; matches the 2009 archive) |
| Wasatch / Park City | Coalville/Park City (KJY60, Lewis Peak) | 162.475 | V SV1 (live NWS data 2026-12-21) |
| Jackson Hole / Tetons | Jackson (KWN39, Snow King Mtn.; lists all of Teton County) | **162.525** | V SV1 (live NWS data 2026-12-21; also Grant Village WNG667 162.450 and Elk Plaza WNG686 162.425 list Teton County) |
| Bozeman / Gallatin Valley | Bozeman (KGG97, Courthouse; Great Falls office) | **162.500** | V SV1 (official county remark: north Gallatin County; Butte WXL79 162.550 also lists Gallatin County) |
| Western Montana | Missoula 162.400; Kalispell 162.550 | | V S4 |
| Reno / Tahoe | Slide Mountain (WXK58) | **162.550** | V S5 |
| Mammoth / Bishop / Mono County | Conway Summit (WNG595) | **162.525** | V S5 |
| Yosemite NP | KAD-94 | **162.450** | V S6 |
| Southern Sierra / Kern Mountains | WXL-89 | 162.550 | V S6 |

- Gaps closed 2026-12-21: Bozeman, Jackson and Salt Lake City are now confirmed on the live NWS transmitter data (SV1); all three show status NORMAL. Coverage is by terrain, so still test at the trailhead. [V SV1; M]

**FRS and GMRS (FCC Part 95)**
- FRS: licensed by rule, so the general public may use the radios without an individual license; channels are shared by listening before you talk; 22 channels in the 462 MHz and 467 MHz range. [V S33]
- All FRS channels are shared with GMRS. GMRS needs an individual license, covers the licensee's immediate family, and since 2017 allows short data messaging and text. [V S34]

**915 MHz LoRa mesh (Meshtastic and similar): ridge-to-ridge vs canyon shadow**
- 902-928 MHz is the North American ISM band for LoRa nodes; low-power hobby radios operate under FCC Part 15 rules (47 CFR 15.247 was read in the Biome #3 build, not re-read today). [E; S34 of Biome #3]
- Geometric line-of-sight horizon between two points at heights h1 and h2 (metres): about 3.57 x (√h1 + √h2) km; radio paths reach about 15% farther. [C]
- Examples: two ridge nodes each 100 m above the valley: about 71 km geometric (82 km radio). A hilltop node 300 m above one 50 m high: about 87 km (100 km radio). [C; real range is cut by terrain, trees and antenna height]
- Canyon shadow: radio does not bend around mountains. A node in a deep drainage may see only the nodes on its slope. Put one relay node on a high point with sight lines into both drainages. [E]

**Cold-temperature battery mechanics (hardware only)**
- USFS: cold weather drains batteries at an accelerated rate and electronics break, so carry a paper map backup. [V S21]
- Lithium cells lose usable capacity and show a voltage sag when cold, so a phone can switch off at "30%" and then work after warming. [E]
- Keep phones, radios and power banks in an inside pocket against your body; put the spare battery inside the sleeping bag overnight. [E]
- Do not charge a lithium battery that is frozen, and do not warm it quickly on a stove or heater; read the device manual for its charge temperature limit. [M]

---

## 7. Primary sources, verification log & Sir decisions
Check date: **2026-12-21 (America/New_York)**. "Read" = body fetched via web-fetch and read. We invented no URL. IDs S9 and S28 are intentionally unused. Failed paths are listed at the end.

### 7a. Source list
Fetched and read (federal unless noted): S1 NWS Denver/Boulder NWR weather.gov/bou/nwrnoaa · S2 NWS Grand Junction weather.gov/gjt/nwr · S3 weather.gov/gjt/nwr_cdotfm · S4 NWS Spokane weather.gov/otx/wxradio · S5 NWS Reno weather.gov/rev/Radio · S6 NWS Hanford weather.gov/hnx/wxradio · S7/S8 NWS station lists WY/UT, 2009 capture, webarchive.library.unt.edu (…/nwr/stations.php?State=WY|UT) · S10 NPS RMNP lightning-safety · S11 NPS RMNP hazards · S12 NPS RMNP rules_regulations · S13 NPS RMNP trail_ridge_road · S14 NPS RMNP learn/nature/alpine_tundra_ecosystem · S15 NPS Yosemite wildregs · S16 NPS Yosemite weather · S17 NPS SEKI minimum-impact-restrictions · S18 avalanche.org slope-angle (A3 + USFS NAC partnership site, not .gov; paraphrased) · S19 avalanche.org home · S20 USFS fs.usda.gov/visit/know-before-you-go/avalanches · S21 USFS Beaverhead-Deerlodge winter-backcountry-safety · S22 NWS safety/cold-wind-chill-chart · S23 NWS media/twc/wind-chill-brochure.pdf · S24 NWS safety/lightning · S25 EPA sunsafety/learn-about-uv-index · S26 EPA radtown UV page · S27 NASA Glenn grc.nasa.gov atmosmet.html · S29 CDC drinking-water hiking/camping treatment · S30 EPA emergency-disinfection-drinking-water · S31 NPS articles/2wayspurifywater · S32 CPSC portable heaters & camping equipment CO page · S33 FCC FRS · S34 FCC GMRS · S35 USGS north-arrows FAQ · S36 USGS US Topo · WMM NOAA NCEI WMM2025 coefficients (tools/wmm/data/WMM2025COF.zip). All URLs are the exact paths we fetched on 2026-12-21; IDs S9 and S28 are unused.

Search-excerpt-only (re-verify before ship): S35b RMNP social post (noon treeline return); S36b NPS RMNP full fire ban release; S37 USFS Inyo NF Ansel Adams/John Muir campfire order (fs.usda.gov/r05/inyo/alerts/ansel-adams-and-john-muir-wilderness-campfire-restrictions); S38 USFS Bridger-Teton Stage 1 release plus a Grand Teton policy excerpt.

Failed or skipped (not cited): fsavalanche.org (now serves an unrelated French motorcycle-dealer directory, not the USFS center; never link it); several NWS pages (404); NPS RMNP weather/backcountry/fire and Grand Teton pages (timeouts); EPA UV-radiation page; USGS contour FAQs; USDA FSIS; the final Inyo/Teton fetch batch (session aborted).

### 7b. Claim-to-source log
| # | Claim | Tag | Source |
|---|---|---|---|
| 1 | Denver 162.550; Dillon 162.400; Grand Junction 162.550; Montrose 162.450 | V | S1 |
| 4 | Treeline/tundra 11,000-11,500 ft in RMNP; Trail Ridge high point 12,183 ft | V | S13, S14 |
| 5 | Lightning: thunder to ~10 mi; summits score 0; below-treeline tree cluster 3; vehicle 10 | V | S10 |
| 6 | Slab avalanches start 30-50°, 96% of 1,000+ in that band, most 34-45° | V | S18 |
| 7 | UV +6% per km elevation | V | S25 |
| 8 | Lapse 6.49 °C/km (3.56 °F per 1,000 ft) | V, C | S27 |
| 9 | EPA 5,000 ft vs CDC/NPS 6,500 ft 3-minute boil | V | S29, S30, S31 |
| 10 | Boiling point 190.6 °F at 11,500 ft | C | S27 |
| 14 | Denver 7.48° E; Jackson 10.64° E; Bozeman 11.09° E; SLC 10.67° E; Bishop 11.98° E; Reno 12.70° E | C | WMM |
| 16 | CO risk higher at altitude; no stoves/heaters inside tents | V | S32 |

### 7b-2. Verification sweep, 2026-12-21 (patch; supersedes any [V-x] it names)
- **SV1** NWS, NOAA Weather Radio transmitter data behind the official station list (page https://www.weather.gov/nwr/stations?State=XX loads it from https://www.weather.gov/source/nwr/JS/ccl-data.js). Read 2026-12-21; file Last-Modified Mon 21 Dec 2026 11:49 AM EST; 1,036 transmitters with status. [V]
- **SV3** USFS Inyo NF, Ansel Adams and John Muir Wilderness Campfire Restrictions (order text read). https://www.fs.usda.gov/r05/inyo/alerts/ansel-adams-and-john-muir-wilderness-campfire-restrictions [V]; replaces S37 excerpt. Also listed on https://www.fs.usda.gov/r05/inyo/alerts [V].
- **SV4** NPS Grand Teton, Current Fire Activity (page updated Nov 10, 2026). https://www.nps.gov/grte/planyourvisit/current-fire-activity.htm [V]; and NPS Grand Teton Fire Safety (general campfire handling; page dated Oct 17, 2019). https://www.nps.gov/grte/learn/nature/firesafety.htm [V].
- **Upgraded V-x to V:** NWR Jackson WY, Salt Lake City UT, Bozeman MT (plus Coalville/Park City); Inyo NF order; Grand Teton campfire rule.
- **Still V-x:** RMNP 2026 Stage 2 full fire ban (S36b); Grand Teton Stage 1 start date July 22, 2026 (S38). NAVCEN not used in this biome.

### 7c. Open decisions for Sir
1. **Boil cutoff wording:** show both federal numbers (EPA 5,000 ft; CDC/NPS 6,500 ft) and tell alpine users to boil 3 minutes everywhere in this biome? (Default: yes, as drafted.)
2. **Avalanche slope band:** your brief said 30°-45°; the source says 30°-50° with most at 34°-45°. Ship the source wording (default) or the narrower band?
3. **Avalanche depth:** this draft is awareness-only (slope, forecast, course, gear named). Add a gated "companion rescue" section only if your clinical last-look covers it; default is no.
4. **NWR gaps:** RESOLVED 2026-12-21. Jackson KWN39 162.525, Salt Lake City KEC78 162.550 and Bozeman KGG97 162.500 are confirmed on the live NWS transmitter data (SV1). Default: ship them with the "test at trailhead" line.
5. **Search-excerpt-only fire rules:** PARTLY RESOLVED 2026-12-21. The Inyo order (SV3) and the Grand Teton campfire rule (SV4) are now read on official pages. Still V-x: RMNP 2026 Stage 2 ban (S36b) and the Teton July 2026 Stage 1 date (S38). Default: label those two "check current order" and drop dates.
6. **Editorial [E/M] claims** (stove cold, filter freeze, batteries, wind-chill formula) have no page read today: ship as "manual first" guidance or hold?
7. **Do not link fsavalanche.org** anywhere in iSurvive; confirm the real USFS NAC link target.
