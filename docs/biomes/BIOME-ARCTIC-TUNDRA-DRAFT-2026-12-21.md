# Arctic & Subarctic Tundra Regional Field Supplement
**iSurvive · North America Biome #7 (Arctic & Subarctic Tundra: Alaska North Slope, Seward Peninsula, Arctic Canada / Nunavut / NWT, coastal Greenland)**
Draft v0.1 · 2026-12-21 · License of this text: Apache-2.0 (original paraphrase; all facts from sources listed in Section 7)

> ## NOT MEDICAL ADVICE — NON-CLINICAL FIELD OPERATIONS SUPPLEMENT ONLY
> This supplement covers weather mechanics, water-source mechanics, shelter and gear mechanics, fuel and stove logistics, navigation, and radio. It contains no medical, clinical, or treatment guidance. For any injury or illness, call 911 (US) or your local emergency number, or activate a 406 MHz beacon, and follow a qualified professional.
> **DRAFT — not cleared to ship.** Sir's clinical last-look is required before any publish (house rule), even though this draft carries no clinical content.

**Tags** (every claim carries one):
- **[V]** = read on an official page on 2026-12-21; the ID maps to Section 7.
- **[V-x]** = read on a non-government page or a search excerpt only; re-verify before ship.
- **[C]** = computed by us from official data or standard physical constants (method in the line).
- **[E]** = editorial field mechanics with no official page read; hypothesis until field-tested.
- **[M]** = depends on your device maker's manual.

**Scope note:** US federal pages are public domain. Canadian and Greenland items are paraphrased only and carry no Canadian-agency page read in this build; every Canadian rule must be checked with the territorial or federal authority before ship (Section 7c).

---

## 1. Biome profile & hazards

**Treeless wind exposure**
- Tundra has no trees to break wind, so wind speed at your body is close to the forecast wind speed. There is no "get behind something" except terrain, snow walls, and your own shelter. [E]
- Wind drives the cold-exposure index and the visibility hazards below. The NWS wind chill formula (read in Biome #6, source S1 there) is defined only at or below 50°F and above 3 mph, and is built on a face model, so it says nothing about your gear's real insulation. [V-prev]
- Worked values from that formula: -20°F at 15 mph = -45°F; -20°F at 25 mph = -51°F; -40°F at 20 mph = -75°F. [C]

**Ground blizzards and flat-light whiteouts**
- A ground blizzard is wind lifting already-fallen snow while the sky above may be clear. Visibility can drop to near zero at eye height while stars or sun remain visible overhead. [E]
- Flat light is a contrast loss: with overcast sky over snow, shadows disappear, so slopes, drifts, and ridges cannot be judged by eye. Travel speed and route choice should assume you cannot see terrain relief. [E]
- Ice fog forms at very low temperatures in calm, clear conditions, from suspended ice crystals; sources include open water, animal herds, and combustion products (read in Biome #6, S2 there). Your own stove and generator exhaust can create it at camp. [V-prev]

**Daylight regimes (polar night and midnight sun)**
- Approximate days per year with the sun fully below the horizon (polar night) or never setting (midnight sun), using a simple solar-declination model and -0.833° refraction/disc correction. [C]
- Nome 64.5°N: about 0 and 0 days. Kotzebue 66.9°N: about 0 and 37. Inuvik 68.4°N: about 33 and 56. Deadhorse 70.2°N: about 57 and 73. Utqiagvik 71.3°N: about 68 and 82. Resolute Bay 74.7°N: about 94 and 105. [C]
- Noon sun elevation is 90° - latitude + solar declination (declination ranges ±23.4°). At Utqiagvik that is about 18.7° at an equinox and about 42° at the June solstice, and negative (sun below horizon) at the December solstice. [C]

**Permafrost and thaw**
- Permafrost is ground that stays at or below freezing for two or more years (defined in Biome #6, S9 there). On tundra only the top "active layer" thaws each summer. [V-prev]
- The thawed layer sits on frozen ground that does not drain, so summer tundra is wet: tussocks (hummocks of sedge) with water between them, shallow ponds, and soft mud. Thermokarst is ground that sinks where ice-rich permafrost melts. Treat slumped, pitted, or newly ponded ground as unstable. [E]

**Sea ice and shorefast ice mechanics**
- Sea ice forms from needle-like frazil crystals that expel salt as they freeze; sheets of ice then thicken through the winter. First-year ice has not survived a summer melt; multiyear ice has, and is much thicker, typically 2 to 4 meters. [V S2]
- Leads are narrow linear cracks that open when floes diverge or shear; they range from a couple of meters to more than a kilometer wide. Pressure ridges form where floes collide and pile up. Seals use leads to breathe, so polar bears hunt near them. [V S2]
- Sea ice drifts with winds and currents. NSIDC describes drift circling the Arctic with prevailing winds and the Beaufort Gyre north of Alaska. Ice you stand on can move relative to land even when it looks solid. [V S2]
- Shorefast ice is sea ice attached to the coast. It can detach under wind and current, and the break can open between you and land with no sign at the surface. Wind direction changes toward offshore are the key cue to check. [E; NWS Alaska ice products not read in this build, see 7c]
- Rule of mechanics for any sea-ice travel: you need the local ice forecast, a local contact, and an exit plan before you leave land. This supplement cannot give ice-thickness rules. [E]

**Polar bear and tundra wildlife camp mechanics (non-medical)**
- USFWS says polar bears use sea ice, marine waters, and land in northern and northwestern Alaska, and are most likely to be met within 25 miles of the coast, especially on barrier islands in July through October. [V S1]
- FWS: avoid high-use spots such as river drainages, coastal bluffs, barrier islands, and ice leads when you can; store food, garbage, and other attractants so odor and access are minimized; do not let a bear get a food reward at camp. [V S1]
- FWS advises containers certified bear-resistant by the Interagency Grizzly Bear Committee, and says an electric fence or alarm system can add protection. [V S1]
- FWS: carry deterrents and know how to use them; travel in groups and make noise; do not run or approach a bear. [V S1]
- NPS Gates of the Arctic requires bear-resistant food containers for overnight visits and issues them free at visitor centers on a first-come basis. [V S5]
- NPS Bering Land Bridge advises cooking and storing food 100 yards (about 91 m) upwind from the sleeping area. [V S6]

---

## 2. Water sourcing & purification mechanics

**Snow vs. sea ice**
- Sea ice starts very salty: NSIDC says new sea ice holds concentrated droplets (brine) in pockets between ice crystals, and that sea ice loses salt as it ages. The older the ice, the lower its salt concentration. [V S2]
- Multiyear ice has survived a summer melt that flushes the brine pockets, so it holds much less brine and more air pockets than first-year ice. [V S2]
- Ocean water in the Arctic runs about 30 to 34 PSU (practical salinity units), freezing near -1.8°C (28.8°F). [V S2]
- Field rule derived from that: young, gray, or damp-looking sea ice is a salty source and not usable. Fresh snow on land is the default source. Old, hard, bluish multiyear ice has the lowest salt, but you cannot tell low enough salinity by eye and a boil does not remove salt; test with a salinity meter if you ever depend on it. [E; salinity-meter need is an editorial recommendation]
- Boiling does not remove salt or other dissolved chemicals. CDC says boiling or disinfecting cannot make water with harmful chemicals safe; use another source. [V S9]

**Fuel cost of melting snow**
- Energy to turn 1 kg of -30°C snow into 100°C water uses 2.1 kJ/kg/K for ice (about 63 kJ to reach 0°C), 334 kJ to melt, and 4.18 kJ/kg/K for the 0 to 100°C rise (about 418 kJ). Total about 815 kJ. [C]
- Starting instead from 20°C water, reaching 100°C needs about 335 kJ. So -30°C snow costs about 2.4 times the fuel per liter of boiling water, before any wind or pot losses. [C]
- Loose snow is mostly air. At an assumed density of 0.1 to 0.3 g/cm3, one liter of water takes roughly 3 to 10 liters of snow, which is why you melt a little water first in the pot and add snow gradually (snow alone can scorch the pot and give you no water). [E]

**Summer tundra water**
- Tundra ponds and tussock pools hold organic matter, silt, and animal waste. Pre-filter through cloth or a coarse filter, then boil. [E for the pre-filter step]
- CDC: boiling is the best way to kill germs; bring clear water to a rolling boil for 1 minute (3 minutes above 6,500 ft). Boiling does not remove chemicals. [V S9]
- CDC adds that UV does not work well in cloudy water, so turbid tundra water must be filtered before UV. [V S9]

**Frozen filter failure mechanics**
- Hollow-fiber filters work through very small pores in thin fibers. Water left in a filter that freezes expands and can crack the fibers; a filter that has frozen may pass germs without any visible damage. Replace any filter that has frozen, and keep it inside your insulation at night. [M, E]

---

## 3. Arctic shelter, wind-load & snow-block mechanics (gear and mechanics only)

**Wind-slab and snow walls**
- Wind packs snow into dense slab. Slab at the right density can be cut into blocks; fresh soft snow cannot. Probe with a pole or shovel for a firm layer before you commit to block cutting. [E]
- A low snow wall on the windward side of a tent reduces wind load but builds a drift in the lee. Leave a gap or build the wall 1 to 2 meters upwind of the tent so the drift forms between wall and tent and not on the tent. [E]

**Snow-block shelter vs. four-season dome**
- A snow-block igloo takes training, a firm slab, and hours; it is quiet, wind-immune, and stays near 0°C inside when heated by body heat only (internal temperature is far above outside in deep cold). [E]
- A four-season geodesic dome tent is faster, lighter, and lets you leave quickly, but it is a thin shell with condensation and wind-load limits set by the pole layout [M].
- Tent anchors on frozen ground and snow: use snow flukes, buried stuff sacks, or buried sticks and skis as deadman anchors, packed and left to sinter (bond) for about 30 to 60 minutes before loading. Plain stakes do not hold in loose snow. [E]

**Condensation, frost, and ventilation (CO and stove mechanics only)**
- Breath and cooking put water vapor in the tent that freezes on walls as frost, which sheds onto sleeping bags. Venting is the main control; every sealed shelter trades warmth for frost. [E]
- CPSC calls CO a colorless, odorless gas, and says portable generators must never be run inside homes or garages (use outside, at least 20 feet away, exhaust facing away). CO alarms on every level at home are CPSC's baseline. [V S7]
- CPSC's pages in this build do not cover tents or snow shelters. Treat cooking in a closed tent or snow shelter as a CO-production risk set by your stove maker's manual: keep a vent open above and below, never run a stove while sleeping, and consider a battery CO alarm rated for the temperature. [E, M]

**Insulation stacking**
- Heat loss to the ground often exceeds loss to the air. Stack insulation under you: closed-cell foam first (it does not compress when wet), then an inflatable pad on top, rated by R-value, then your bag. R-values of stacked pads add. [E]

---

## 4. Treeless firecraft & liquid-fuel stove mechanics

**No timber, no wood fire**
- Open tundra has no woody timber. Dwarf willow, birch, and shrubs are low, wet, and often legally or ecologically off-limits for fuel. Coastal driftwood may exist but may belong to local people or be protected. [E]
- So fuel for heat and water is what you carry. Planning rule: all cooking and water heat comes from carried liquid fuel, with a margin for storm days. [E]

**Canister stoves and cold**
- Canister stoves work by the gas boiling off from liquid in the can. Isobutane boils at about -11.7°C (11°F) and normal butane near -0.5°C, so pressure collapses in cold; propane is far better. [C, standard physical constants]
- Practical output loss starts earlier, near -7°C (about 20°F) in many canister blends (your task's rule of thumb). [E, M]

**Liquid-fuel stoves (white gas / kerosene)**
- Liquid-fuel stoves pressurize the fuel bottle with a hand pump; pressure forces liquid fuel to a vaporizing tube heated by the flame. Priming means burning a small amount of fuel in a cup or priming pan to warm the tube so the stove can run on vapor. [E]
- Wind shielding: a foil or metal shield around the burner reduces flame loss. Do not wrap a shield tight around the fuel bottle, because a hot bottle with a closed shield can overpressure and fail. Leave air gaps and follow your stove maker. [M, E]

**Summer tundra fire risk**
- Dry summer tundra has peat, lichen, and dead sedge that burn; peat can smolder and carry fire below the surface. [E; NPS Gates of the Arctic and BLM Alaska fire-restriction pages were not read in this build, see 7c]
- Use stove fire only, on bare mineral ground or gravel bars, and check current area restrictions. Before ship, confirm NPS Gates of the Arctic, NPS Bering Land Bridge, and BLM Alaska rules. [E]

---

## 5. High-latitude Arctic navigation & magnetic blackout zones

**WMM2025: our own computed values**
- Script: tools/wmm/wmm_arctic_check.py reads the official NCEI WMM2025 coefficient file in tools/wmm/data/ and prints the NOAA test values first. All 12 test lines matched exactly (declination, dip, X, Y, Z at 2025.0 and 2027.5). [C, V S3]
- Epoch used: 2026.97 (2026-12-21). Declination east is positive. H is horizontal intensity in nT. Dip is magnetic inclination. [C]

| Hub | Declination | Dip | H (nT) | Zone | Drift (deg/yr) |
|---|---|---|---|---|---|
| Utqiagvik AK | +9.94° E | 80.64° | 9,291 | ok | -0.50 |
| Prudhoe Bay / Deadhorse AK | +13.86° E | 80.55° | 9,362 | ok | -0.46 |
| Kotzebue AK | +8.07° E | 77.03° | 12,627 | ok | -0.38 |
| Nome AK | +7.03° E | 74.97° | 14,409 | ok | -0.33 |
| Inuvik NT | +18.39° E | 80.98° | 8,967 | ok | -0.39 |
| Iqaluit NU | -23.86° W | 80.17° | 9,683 | ok | +0.37 |
| Resolute Bay NU | -14.74° W | 86.62° | 3,377 | CAUTION | +0.60 |
| Nuuk, Greenland | -23.61° W | 78.02° | 11,429 | ok | +0.36 |

- All eight values are [C], from WMM2025 with sea-level or station-height inputs listed in the script.
- Spread of declination across the table: +18.39° E (Inuvik) to -23.86° W (Iqaluit), a swing of 42.25°. A compass bearing from the Iqaluit declination used at Inuvik would be off by that amount. [C]

**Blackout and caution zones**
- NOAA defines Blackout Zones as areas around the north and south magnetic poles where horizontal intensity H is below 2,000 nT; there WMM declination is not accurate and compasses are unreliable. A Caution Zone is 2,000 nT <= H < 6,000 nT around their perimeter, where compasses may not be fully accurate. [V S4]
- Correction to the premise of this task: Resolute Bay computes H = 3,377 nT, which is inside the Caution Zone, not inside the Blackout Zone. It is the only hub in our table that is in either zone. [C]
- Why dip matters: at 86.62° dip the field is almost vertical. The horizontal component that pushes a compass needle is only about 3,377 nT against a total field near 57,000 nT. Needle drag, tilt, and local rocks matter more, and a standard compass balanced for another latitude can stick or tilt. [C, E]
- Local magnetic anomalies can exceed 10° of declination error and WMM does not include crust, ionosphere, or magnetosphere effects. Treat declination as a starting point and verify against GPS or a sun bearing. [V S4]
- Drift matters: Resolute's declination changes about +0.60° per year and Utqiagvik's about -0.50° per year. In a 5-year model window that is about 3° at Resolute and 2.5° at Utqiagvik. A map printed with a different date has the wrong declination. [C]

**Solar and shadow orientation (works with the sun above the horizon)**
- Shadow-stick method: mark the tip of a stick's shadow, wait at least 15 minutes, and mark again. The line from the first to second mark runs approximately west to east. Valid at any latitude. [E]
- At solar noon the sun is due south of you (from the Northern Hemisphere at high latitudes it is low but still south). Solar noon time depends on longitude and time zone; compute it from your longitude. [E, C]

**Sastrugi and wind clues**
- Sastrugi are wind-sculpted ridges in snow. Their long axes align with the prevailing wind during the storm that made them. On a repeating-wind coast this can be a stable direction clue, but check against GPS or a bearing at trip start since a storm from another direction rewrites them. [E]

**Practical navigation rule**
- On this biome the order of trust is: GPS with spare power and a downloaded map, then a sun bearing, then compass (with the zone and declination above), then sastrugi. Carry a printed map with a grid and write the declination for your trip date on it. [E]

---

## 6. Regional offline comms

**NOAA Weather Radio, US Arctic hubs**
- NWR uses seven frequencies, 162.400 through 162.550 MHz in 25 kHz steps. [V S11]
- Official NWS transmitter data (read 2026-12-21, file modified 11:49 AM EST): Utqiagvik (Barrow) KZZ53 162.550, status **OUT OF SERVICE**; Kotzebue KWN30 162.550, status **DEGRADED**; Nome (Fort Davis) WXJ62 162.550, status NORMAL; Fairbanks (Ester Dome) WXJ81 162.550; Anchorage KEC43 162.550. [V SV1] Frequencies match the earlier non-government list; the status flags are new.
- Prudhoe Bay / Deadhorse: none of the 52 Alaska transmitters in the official NWS list is named Prudhoe Bay or Deadhorse, and the only North Slope Borough entry is Utqiagvik KZZ53 (north part, currently out of service). Treat the North Slope as having no working NWR signal. [V SV1]
- Status as of 2026-12-21 11:49 AM EST on the official list: KWN30 Kotzebue DEGRADED; KZZ53 Utqiagvik OUT OF SERVICE. Status changes daily; recheck before ship. [V SV1]
- The NWS Juneau NWR page we read covers Southeast Alaska only and gave no Arctic hubs. We did not reach an official NWS Alaska transmitter table for the North Slope. [V S10] The official transmitter table for all Alaska is now read (SV1).
- Weatheradio Canada is officially out of service per ECCC (found in Biome #6; re-verify before ship). Do not publish a Canadian NWR table. [V-prev]

**USCG marine VHF**
- Channel 16 is 156.800 MHz, international distress, safety, and calling. US ships required to carry radio, USCG, and most coast stations keep a listening watch there. [V-x S13, search excerpt of NAVCEN] NAVCEN returned 403 to both fetch and curl on 2026-12-21, so this stays V-x.
- 47 CFR 80.148 sets the watch rule on 156.8 MHz. [V-x]
- Marine VHF is line-of-sight; range on open ice is limited by antenna height. Hand-held sets run 5 W maximum on US models. [E]
- Arctic marine weather broadcast schedules and NAVAREA XVII bulletin coverage were not read from official pages in this build. [E, see 7c]

**GMRS / FRS / 915 MHz LoRa**
- FRS and GMRS handhelds are short-range on flat terrain, typically a couple of kilometers or less. GMRS needs an FCC license; FRS does not. [E; FCC page not read in this build]
- 915 MHz LoRa mesh nodes cover tens of kilometers with line-of-sight and antenna height, but their ISM band rules and your device's duty-cycle limits apply. [E, M]

**Satellite look angles (geostationary) vs. polar-orbiting (LEOSAR)**
- Geostationary satellites sit over the equator, so they appear lower in the southern sky as latitude rises. [E]
- Computed highest geostationary elevation from each hub, assuming the best-placed satellite at the hub's own longitude: Nome 17.2°; Kotzebue 14.7°; Utqiagvik 10.1°; Deadhorse 11.3°; Inuvik 13.2°; Resolute Bay 6.7°; Iqaluit 18.0°; Nuuk 17.5°. [C]
- Against specific satellite longitudes (e.g., 137°W and 75°W) values are lower; at Resolute from 137°W the angle is only 2.6° and from Utqiagvik at 75°W it is negative (below horizon). [C]
- A hill, ridge, or pressure ridge to the south of you can block a low satellite. So for any device that depends on a geostationary link, stand where you have a clear southern horizon. [E]
- NOAA SARSAT: LEOSAR satellites orbit at about 850 km, inclined 99° (polar orbits), circling every 102 minutes; they have a narrow view and must pass over a beacon before locating it. [V S8]
- NOAA SARSAT: 9 active geostationary (GEOSAR) satellites carry search-and-rescue payloads and detect activated 406 MHz beacons immediately; MEOSAR is one of three constellations providing worldwide 406 MHz detection. [V S8]
- Cospas-Sarsat material in search excerpts says LEOSAR covers the polar regions that lie beyond geostationary coverage. [V-x]
- Practical point: a 406 MHz beacon activated on open tundra gets detected by polar-orbiting and medium-orbit satellites even where a geostationary link is poor. Register the beacon and keep it in the open with a clear sky. [E for the practical wording; V S8 for the satellite facts]

**Cold battery and solar mechanics**
- Lithium-ion cells lose usable capacity in the cold and must not be charged near or below freezing; the exact limits come from the cell maker. Keep batteries inside your jacket, and swap warm ones in. [M, E]
- Solar panels: noon sun at Utqiagvik is about 18.7° at equinox and about 42° in June, and zero in December. Tilt the panel toward the low sun (near-vertical in shoulder season) and pair it with a power bank held warm; do not plan on panels in polar night. [C, E]

---

## 7. Primary sources, verification log & Sir decisions

### 7a. Source list
Pages read 2026-12-21 unless noted.
- **S1** USFWS, Polar Bear Interaction Guidelines. https://www.fws.gov/pb-interaction-guidelines [V]
- **S2** NSIDC, Science of Sea Ice. https://nsidc.org/learn/parts-cryosphere/sea-ice/science-sea-ice [V]
- **S3** NOAA NCEI, World Magnetic Model product page (WMM2025 valid to end 2029). https://www.ncei.noaa.gov/products/world-magnetic-model [V]
- **S4** NOAA NCEI, WMM Accuracy, Limitations, and Error Model (blackout and caution zones). https://www.ncei.noaa.gov/products/world-magnetic-model/accuracy-limitations-error-model [V]
- **S5** NPS, Gates of the Arctic: Safety. https://www.nps.gov/gaar/planyourvisit/safety.htm [V]
- **S6** NPS, Bering Land Bridge: Safety. https://www.nps.gov/bela/planyourvisit/safety.htm [V]
- **S7** CPSC, Carbon Monoxide Information Center. https://www.cpsc.gov/Safety-Education/Safety-Education-Centers/Carbon-Monoxide-Information-Center [V]
- **S8** NOAA SARSAT, Search and Rescue Satellites. https://www.sarsat.noaa.gov/search-and-rescue-satellites/ [V]
- **S9** CDC, Water Treatment Options When Hiking, Camping, or Traveling. https://www.cdc.gov/drinking-water/prevention/water-treatment-hiking-camping-traveling.html [V]
- **S10** NWS Juneau, NOAA Weather Radio (Southeast Alaska only). https://www.weather.gov/ajk/nwr [V]
- **S11** NWS, NWR Station Listing (frequency list only; no transmitter table). https://www.weather.gov/nwr/station_listing [V]
- **S12** radiostation.info, Alaska weather radio stations (non-government). https://radiostation.info/weather/alaska/ [V-x]
- **S13** USCG NAVCEN, US VHF Channel Information (read as search excerpt only; page not fetched). https://www.navcen.uscg.gov/us-vhf-channel-information [V-x]
- **S14** WMM2025COF coefficient file and NOAA test values, local copy tools/wmm/data/WMM2025COF.zip [V]
- **Carried from Biome #6 (read earlier on 2026-12-21, not re-read):** NWS wind chill (S1 there), NWS ice fog (S2 there), NPS permafrost definition (S9 there), ECCC Weatheradio Canada out-of-service notice. [V-prev]
- Fetch tally: 15 page fetches (11 returned content; 4 failed or timed out: EPA emergency disinfection, SARSAT emergency-beacons, NAVCEN maritime page, NWS Alaska NWR page), plus 6 searches.

### 7b. Claim-to-source log
| Claim | Source | Tag |
|---|---|---|
| Polar bears within 25 miles of coast, esp. barrier islands Jul-Oct | S1 | V |
| Avoid river drainages, bluffs, barrier islands, ice leads; bear-resistant containers | S1 | V |
| Gates of the Arctic requires bear-resistant containers | S5 | V |
| Cook/store food 100 yards upwind (Bering Land Bridge) | S6 | V |
| First-year vs multiyear (2-4 m); leads and ridges; drift | S2 | V |
| Young sea ice is salty; salinity drops with age; Arctic Ocean 30-34 PSU | S2 | V |
| Boil 1 min (3 min above 6,500 ft); boiling does not remove chemicals | S9 | V |
| Blackout Zone H < 2,000 nT; Caution 2,000-6,000 nT | S4 | V |
| WMM2025 valid to end of 2029; test values match | S3, S14 | V, C |
| Eight-hub declination, dip, H table | wmm_arctic_check.py | C |
| Resolute Bay in Caution Zone, not Blackout Zone (H = 3,377 nT) | script + S4 | C |
| LEOSAR 850 km, 99° inclination, 102-minute orbit; 9 GEOSAR | S8 | V |
| GEO elevation angles per hub | script (geometry) | C |
| NWR 162.550 at Utqiagvik (OUT OF SERVICE), Kotzebue (DEGRADED), Nome; no Prudhoe/Deadhorse transmitter | V | SV1 (supersedes S12) |
| Channel 16 = 156.800 MHz | S13 | V-x |
| CO risk from generators; alarms | S7 | V |
| Snow-melting energy 2.4x | constants | C |
| Daylight day counts | declination model | C |
| Shorefast ice, thermokarst, tent anchoring, stove technique, battery behavior | none | E |

### 7b-2. Verification sweep, 2026-12-21 (patch; supersedes any [V-x] it names)
- **SV1** NWS, NOAA Weather Radio transmitter data behind the official station list (page https://www.weather.gov/nwr/stations?State=XX loads it from https://www.weather.gov/source/nwr/JS/ccl-data.js). Read 2026-12-21; file Last-Modified Mon 21 Dec 2026 11:49 AM EST; 1,036 transmitters with status. [V]
- **Upgraded V-x to V:** NWR Utqiagvik/Barrow, Kotzebue, Nome, plus Anchorage and Fairbanks; Deadhorse/Prudhoe Bay = no transmitter listed.
- **Still V-x:** USCG NAVCEN VHF Channel 16 = 156.800 MHz (page blocked, 403 to fetch and curl).

### 7c. Open decisions for Sir
1. **Resolute Bay premise:** the task assumed Resolute sits inside the Blackout Zone. WMM2025 computes H = 3,377 nT (Caution Zone). Keep this correction as written? (Recommended: yes.)
2. **Arctic NWR table:** RESOLVED 2026-12-21. The official NWS Alaska transmitter data is read (SV1): Utqiagvik KZZ53 (out of service), Kotzebue KWN30 (degraded), Nome WXJ62 all 162.550; no Deadhorse transmitter exists in the list. Default: ship the table with status flags and a "check status, may be down" line.
3. **Canada and Greenland:** no Canadian or Greenlandic agency page was read; ECCC Weatheradio out-of-service is carried from Biome #6. Do you want a separate Canada/Greenland annex before any publish?
4. **Sea ice:** this draft gives mechanics only. NWS Alaska ice products, local ice-forecast and community contacts were not read. Add a "never travel on sea ice without a local contact" boxed note, or a dedicated sea-ice annex?
5. **Fire rules:** NPS Gates of the Arctic and BLM Alaska restrictions were not read; Section 4 summer fire is [E]. Verify before ship?
6. **USCG VHF page:** read only as a search excerpt. Re-fetch NAVCEN before ship? STILL OPEN 2026-12-21: navcen.uscg.gov returned 403 to fetch and curl; Channel 16 stays V-x. Default: keep the line tagged V-x.
7. **Clinical last-look:** this draft contains no clinical content; Sir's last-look remains required before any publish.
8. **Polar bear content:** wildlife-encounter mechanics from FWS are included as camp and storage logistics only. Confirm that is acceptable under the non-clinical rule.
