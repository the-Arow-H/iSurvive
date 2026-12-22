# iSurvive Global Biome Coverage Plan
**Plan v0.2 · 2026-12-21 (v0.2: all 12 biome drafts built; full usage benchmark and verification-sweep results added) · Owner: iSurvive PM · License of this text: Apache-2.0**
Scope: sequence, template, guardrails, and usage benchmark for building region-by-region field supplements until terrestrial coverage is complete. All 12 biome drafts (#1-#12) are built as of 2026-12-21 12:22 PM EST; none is cleared to ship.

> ## NOT MEDICAL ADVICE — NON-CLINICAL FIELD OPERATIONS SUPPLEMENT ONLY
> Every biome supplement carries this banner. Zero first-aid, medical, clinical, treatment, or foraging content until Sir's clinical last-look. Nothing publishes, buys, spends, or posts externally without Sir's explicit stamp.

---

## 1. Baseline usage snapshot
| Reading | Time (America/New_York) | Weekly limit used (Ultra, shared with other apps) | Grok Bot's part of that | Reset |
|---|---|---|---|---|
| **Baseline (before Biome #2)** | 2026-12-21 9:31 AM EST | **71.1%** | **11.6%** | Tue 2026-12-22 2:09 AM EST |
| Mid-run (research under way) | 2026-12-21 9:38 AM EST | 72.8% | not split out | same |
| **After Biome #2 built** (before this plan was written) | 2026-12-21 9:42 AM EST | **72.8%** | **11.9%** | same (16h 27m left) |

- Headroom left at 9:42 AM EST: 100 - 72.8 = **27.2 points** of the weekly limit, until the 2:09 AM reset.
- No on-demand credits left ($0), so running out of included usage stops Grok Bot until reset. The plan below treats that as a hard ceiling. [source: usage report]

## 2. Biome #2 benchmark (first measured data point)
- **Measured cost of Biome #2 (research + write + verify): +0.3 points of Grok Bot's share** (11.6% → 11.9%). The shared total moved +1.7 points over the same window (71.1% → 72.8%), but most of that came from other apps and bots running at the same time; it cannot be attributed to this build.
- **Caveats:** readings come at 0.1-point resolution, so a +0.3 reading can be anywhere from about +0.2 to +0.4 of true cost; other Grok Bot agents ran in parallel, so +0.3 is an **upper-bound proxy**, not an exact figure; Biome #2 landed above its word target (about 5,000 words in Sections 1-6, about 7,170 in the file; see section 5).
- **Projection for the remaining 10 biomes at the Biome #2 rate:** 10 x 0.3 = **about 3 points** of Grok Bot's share (range about 2 to 5 points with the caveats above). That is roughly 11% of the 27.2 points of headroom left today.
- **Planning rule:** re-read usage after each biome and replace the 0.3 estimate with the running average. Stop and report if a single biome costs more than 1.0 point or if the weekly total passes 90%. [proposal; Sir may change the stop line]

## 3. The 12-biome global sequence
Method: build one **core biome physics** layer once (heat, cold, water, shelter, fire, navigation, radio mechanics as principles) and attach a **swappable regional annex** per biome (local hazards, authorities, radio channels, declination, rules). North America first; then the same core with new annexes for the rest of the world.

| # | Biome | Anchor region | Status | Output file |
|---|---|---|---|---|
| 1 | Eastern Temperate Forest | Southern Appalachians (WNC / Blue Ridge) | **DONE** | BIOME-APPALACHIAN-DRAFT-2026-12-21.md |
| 2 | Hot Arid Desert | US Southwest (Sonoran / Mojave / Chihuahuan) | **DONE (draft), usage benchmark logged** | BIOME-HOT-DESERT-SW-DRAFT-2026-12-21.md |
| 3 | Temperate Coniferous & Coastal Rainforest | Pacific Northwest / Cascadia | **DONE (draft)** | BIOME-PNW-RAINFOREST-DRAFT-2026-12-21.md (4,411 words) |
| 4 | Alpine & High-Mountain | Rockies / Sierra Nevada | **DONE (draft)** | BIOME-ALPINE-ROCKIES-SIERRA-DRAFT-2026-12-21.md (4,456 words) |
| 5 | Temperate Grasslands & Steppe | Great Plains | **DONE (draft)** | BIOME-GREAT-PLAINS-DRAFT-2026-12-21.md (4,474 words) |
| 6 | Boreal Forest / Taiga | Interior Alaska / Yukon / NWT / northern Canada / Boundary Waters | **DONE (draft)** | BIOME-BOREAL-TAIGA-DRAFT-2026-12-21.md (4,293 words) |
| 7 | Arctic & Polar Tundra | Alaska North Slope / Arctic Canada | **DONE (draft)** | BIOME-ARCTIC-TUNDRA-DRAFT-2026-12-21.md (4,421 words) |
| 8 | Mediterranean Woodland & Scrub | California chaparral / Mediterranean Basin | **DONE (draft)** | BIOME-MEDITERRANEAN-CHAPARRAL-DRAFT-2026-12-21.md (4,413 words) |
| 9 | Subtropical Wetland & Coastal Plain | US Gulf / Southeast | **DONE (draft)** | BIOME-SUBTROPICAL-WETLAND-GULF-DRAFT-2026-12-21.md (4288 words) |
| 10 | Cold Desert & High-Desert Basin | Great Basin / Colorado Plateau / Wyoming Basin (+ Patagonia / Gobi principles) | **DONE (draft)** | BIOME-COLD-DESERT-GREAT-BASIN-DRAFT-2026-12-21.md (4,263 words) |
| 11 | Tropical Moist Rainforest | Puerto Rico (El Yunque) / Hawaiʻi (windward) / American Samoa (US anchors) + global annex | **DONE (draft)** | BIOME-TROPICAL-RAINFOREST-DRAFT-2026-12-21.md (4,456 words) |
| 12 | Tropical Savanna & Dry Monsoon | US Pacific / Caribbean analogs (Guam / Northern Marianas, St. John USVI, leeward Hawaiʻi) + global annex | **DONE (draft)** | BIOME-TROPICAL-SAVANNA-MONSOON-DRAFT-2026-12-21.md (4,460 words) |

**Federal anchors expected per biome (original planning list, kept for history; the real verification status is in each draft's Section 7 and in Section 8 below):**
| # | Likely federal sources (examples to check, not claims) |
|---|---|
| 3 | NWS Seattle/Portland/Medford NWR pages, NPS Olympic / Mount Rainier, USGS landslide and volcano pages, NWS tsunami pages, USFS fire restrictions |
| 4 | NPS Rocky Mountain / Sequoia-Kings Canyon / Yosemite, NWS Denver/Reno NWR, avalanche and lightning pages from NWS and USFS, EPA/CDC boil standard at altitude |
| 5 | NWS tornado and severe weather safety pages, NWS Norman/Dodge City NWR, USDA/NPS prairie fire pages, BLM grassland rules |
| 6 | NWS Fairbanks / Anchorage NWR, NPS Denali, USFS/Alaska fire sources, USGS permafrost and river-ice pages |
| 7 | NWS Fairbanks/Barrow, NPS Gates of the Arctic, USGS permafrost, NOAA sea-ice pages, Arctic-specific WMM caveat (high-latitude declination error) |
| 8 | Cal Fire is state (flag); federal: USFS/BLM fire restrictions, NWS fire weather, USGS debris-flow after fire, EPA smoke pages |
| 9 | NWS hurricane and storm surge pages, FEMA, NPS Everglades/Big Cypress, USGS flood data, NWS Gulf NWR |
| 10 | BLM Great Basin, NPS Great Basin, NWS Elko/Salt Lake NWR; Central Asia is outside US federal reach (see decision 1) |
| 11 | NPS Hawaii Volcanoes / Haleakala, NWS Honolulu/San Juan NWR, USGS volcano and landslide pages, CDC mosquito-borne travel notices (non-clinical use only) |
| 12 | NWS Honolulu/Guam/San Juan, NOAA climate and drought pages, USAID/FEMA global guides if public domain, CDC travel pages |

## 4. Standard 7-section phone-first template (every biome)
1. **Biome profile & hazards:** terrain, weather swings, flood/fire/avalanche/storm hazard thresholds, with measured numbers.
2. **Water sourcing & purification mechanics:** source types, sediment, boil standards (flag the CDC/NPS 6,500 ft vs EPA 5,000 ft disagreement), storage. No medical hydration protocols.
3. **Shelter & thermal mechanics (gear and site only):** site selection, geometry, insulation or shade, wind anchoring.
4. **Firecraft & fire restrictions:** current land-manager rules first; fuel and containment mechanics second.
5. **Topo navigation & wayfinding:** USGS quads, WMM2025 declination by hub (script: /workspace/ops/isurvive/tools/wmm/), handrails, vehicle-stay vs foot-travel rules.
6. **Regional offline comms:** NOAA Weather Radio frequencies by hub, FRS/GMRS (FCC Part 95), 915 MHz LoRa line-of-sight behavior, power-device mechanics.
7. **Primary sources, verification log & Sir decisions:** numbered source list with status, claim-to-source table, [E] list, open locks.

**Tag discipline (every claim line carries one):**
- **[V]** verified against a US federal / public-domain source (ID maps to Section 7).
- **[C]** computed by us from federal data (method stated).
- **[E]** editorial mechanics, no federal source found; hypothesis until field-tested.
- **[M]** depends on your device maker's manual.

**Hard non-clinical guardrail (checked by grep before every handoff):**
- Top banner on every file: `NOT MEDICAL ADVICE — NON-CLINICAL FIELD OPERATIONS SUPPLEMENT ONLY`.
- No first-aid, treatment, body-condition, hydration protocol, bite/sting, or foraging content. Source pages that carry such advice are read for logistics facts only and never quoted.
- Grep gate: `grep -iE 'first-aid|tourniquet|hypothermia|heatstroke|heat stroke|dehydration treatment|snakebite|venoms|edible|forag|medic|cpr|wound'` must match only the banner lines.
- Sir's clinical last-look gates every ship even when a draft is clean.
- Paraphrase only; no copied text; no federal photos, maps, or diagrams; no invented URLs or numbers. 403/5xx fetch failures are logged honestly in Section 7.

## 5. Per-biome build SOP and measured cost drivers
1. **Plan (small):** read the prior biome's header, list the 6-8 federal pages per section, pick hub cities.
2. **Research (largest cost):** live fetch of NWS/NPS/USGS/BLM/EPA/CDC/FCC/NOAA pages; keyword-search the markdown in code, print only the passages needed. In Biome #2 roughly 60-70 fetch attempts and about 20 search queries were made; roughly a quarter of fetch attempts failed (404, timeout, 5xx) and were logged.
3. **Compute:** reuse the WMM script; add a new hub table (Biome #2 added wmm_sw_desert_check.py; 12/12 NOAA test values match).
4. **Write:** one file, 7 sections.
5. **Verify:** word count, grep gate, secrets scan (`python3 /workspace/ops/house/guards/secrets_scan.py`, exit 0 required).
6. **Benchmark:** read usage after the file is saved and log it in section 6.

**Length control:** Biome #1 is 4,888 words; Biome #2 is about 7,170 total (about 5,030 in Sections 1-6 plus about 2,140 in Section 7). The target was 3,000-4,000. Cost levers for #3-#12: cap Section 7a at one line per source, cap each section at about 600 words, and cut [E]-only sub-bullets. A leaner template should lower the per-biome cost below the Biome #2 benchmark.

**Parallelism:** biomes 3-12 are independent after the template is fixed; helpers can build two at a time, but parallel runs make the per-biome reading less clean (shared usage meter). For clean benchmarks, build the next two in series, then decide.

## 6. Benchmarking table: 12-biome status and weekly-usage readings (2026-12-21)
Readings are the live weekly usage-limit figure for Sir's Ultra plan (resets Tue 2026-12-22 at 2:09 AM EST). Times are America/New_York (EST).

| # | Biome | Output file | Words | Post-build reading | Time (EST) | Change vs previous reading (pts) |
|---|---|---|---|---|---|---|
| - | Baseline before #2 | n.a. | n.a. | **71.1%** | 9:31 AM | n.a. |
| 1 | Eastern Temperate Forest (Appalachians) | BIOME-APPALACHIAN-DRAFT-2026-12-21.md | 4,860 | not recorded (built earlier today, before the sequence benchmark) | n.a. | n.a. |
| 2 | Hot Arid Desert (US Southwest) | BIOME-HOT-DESERT-SW-DRAFT-2026-12-21.md | 7,169 | **72.8%** | 9:43 AM | +1.7 |
| 3 | PNW / Cascadia Rainforest | BIOME-PNW-RAINFOREST-DRAFT-2026-12-21.md | 4,411 | **75.6%** | 9:55 AM | +2.8 |
| 4 | Alpine & High-Mountain (Rockies/Sierra) | BIOME-ALPINE-ROCKIES-SIERRA-DRAFT-2026-12-21.md | 4,458 | **77.9%** | 10:17 AM | +2.3 |
| 5 | Temperate Grasslands (Great Plains) | BIOME-GREAT-PLAINS-DRAFT-2026-12-21.md | 4,474 | **78.5%** | 10:23 AM | +0.6 |
| 6 | Boreal Forest / Taiga | BIOME-BOREAL-TAIGA-DRAFT-2026-12-21.md | 4,293 | **79.3%** | 10:31 AM | +0.8 |
| 7 | Arctic & Subarctic Tundra | BIOME-ARCTIC-TUNDRA-DRAFT-2026-12-21.md | 4,421 | **83.5%** | 11:53 AM | +4.2 (pre-build reading was 83.4% at 11:48 AM after a ~1h15m gap on the shared plan, so the build itself moved +0.1) |
| 8 | Mediterranean & Chaparral | BIOME-MEDITERRANEAN-CHAPARRAL-DRAFT-2026-12-21.md | 4,413 | **83.9%** | 11:58 AM | +0.4 |
| 9 | Subtropical Wetland / Gulf Coast | BIOME-SUBTROPICAL-WETLAND-GULF-DRAFT-2026-12-21.md | 4,288 | **84.5%** | 12:04 PM | +0.6 |
| 10 | Cold Desert / Great Basin | BIOME-COLD-DESERT-GREAT-BASIN-DRAFT-2026-12-21.md | 4,263 | **84.8%** | 12:09 PM | +0.3 |
| 11 | Tropical Moist Rainforest | BIOME-TROPICAL-RAINFOREST-DRAFT-2026-12-21.md | 4,456 | **85.5%** | 12:15 PM | +0.7 |
| 12 | Tropical Savanna & Monsoon | BIOME-TROPICAL-SAVANNA-MONSOON-DRAFT-2026-12-21.md | 4,460 | **85.7%** | 12:22 PM | +0.2 |

**Totals:** 71.1% (9:31 AM) to 85.7% (12:22 PM) is +14.6 points of weekly limit across the window; word total about 56,000 across 12 drafts (sum of the Words column: 4,860 + 7,169 + 4,411 + 4,458 + 4,474 + 4,293 + 4,421 + 4,413 + 4,288 + 4,263 + 4,456 + 4,460 = 55,966).

> **Footnote:** the weekly usage limit is shared with other apps on Sir's Ultra plan, so each delta reflects total plan usage during that window, not Grok Bot alone. Readings have 0.1-point resolution. The only Grok Bot-only split taken today is the Biome #2 pair in Section 2 (11.6% to 11.9%); no Grok Bot-only split was taken for #3-#12. No reading was taken after the verification sweep in Section 8.

**Remaining-cost projection:** superseded. The original estimate (0.3 x 10 = about 3 points of Grok Bot's own share) did not hold up as a plan-wide figure: shared-plan readings moved +12.9 points between the #2 reading (72.8%) and the #12 reading (85.7%), most of it not attributable to this build because of other apps. Do not reuse 0.3 as a per-biome cost.

## 7. Open Sir decisions (locks needed before scaling past #3)
1. **Source scope for global coverage.** US federal sources cannot document Central Asia, Mediterranean Basin, or tropical regions outside US territories. Choices: (a) cover only US-territory analogs (Hawaii, Puerto Rico, Guam, Gulf) and mark global as "principles only"; (b) allow open-licensed national agencies (for example Environment Canada, WHO) after a license check; (c) hold #10-#12 until a source policy is set. Recommended: (a) now, (b) later.
2. **Boil cutoff:** 6,500 ft (CDC/NPS) vs 5,000 ft (EPA). Proposed single default for all biomes: 3 minutes above 5,000 ft, 1 minute below.
3. **Length target:** hold to 3,000-4,000 words as written, or accept about 5,000 for the richer biomes (Biome #1 is 4,888).
4. **Run order and stop line:** continue 3-12 in the listed order, or reorder by your own usage (e.g., Cascadia and Alpine first for the Rockies/PNW audience). Proposed stop: any biome over 1.0 point, or total weekly use above 90%.
5. **State and county rules** (burn bans, regional radio repeater maps) stay out of scope unless you want a separate state-source pass per biome.
6. **Clinical last-look** and any later first-aid annex remain yours; none of this plan unlocks that content.
7. **Biome #1 and #2 ship status:** both are drafts; neither ships without your stamp.

## 8. Verification sweep, 2026-12-21 (Biomes #4-#12 flagged [V-x] gaps)
Method: the official NWS station-list pages load their data from one public file, https://www.weather.gov/source/nwr/JS/ccl-data.js (Last-Modified Mon 21 Dec 2026 11:49 AM EST; 1,036 transmitters with status). Hubs were read from that file. Park and agency rules were read on nps.gov and fs.usda.gov pages. Every patched draft now has a Section 7b-2 listing what was upgraded and what is still open.

| Biome file patched | Upgraded V-x to V | Still open |
|---|---|---|
| #4 Alpine | NWR Jackson KWN39 162.525, Salt Lake City KEC78 162.550, Bozeman KGG97 162.500 (+Coalville 162.475); Inyo NF order 05-04-50-25-04; Grand Teton campfire rule | RMNP 2026 Stage 2 ban; Teton July 2026 Stage 1 date |
| #6 Boreal | NWR Anchorage KEC43, Fairbanks WXJ81 (both 162.550), Ely KXI44 162.500 | S24 university page; Canada GMRS power rule |
| #7 Arctic | NWR Utqiagvik KZZ53 (OUT OF SERVICE), Kotzebue KWN30 (DEGRADED), Nome WXJ62 (162.550 each); no Deadhorse/Prudhoe transmitter exists | NAVCEN Channel 16 (403 to fetch and curl) |
| #8 Mediterranean | NWR Los Angeles KWO37 162.550, Santa Barbara KIH34 162.400, San Diego KEC62 162.400 | LA Red Flag product (mirror) |
| #9 Gulf | NWR New Orleans KHB43 162.550, Galveston KHB40 162.550 (+Tomball 162.400), Tampa Bay KHB32 162.550, Mobile KEC61 162.550; Everglades wilderness permit and fire/grill rules | NAVCEN Channel 16; chickee capacity; alligator setbacks |
| #10 Cold Desert | NWR Elko WXL28 162.550 (OUT OF SERVICE), Moab WNG556 162.475, Salt Lake City 162.550; dust-storm steps via Arizona DOT (state source) | NWS dust page has no step text |
| #11 Tropical Moist | NWR San Juan WXJ69 162.400, Maricao WXJ68 162.550; Kulani Cone corrected to 162.550 | El Yunque NF fire rule (no official page states one) |
| #12 Savanna | NWR USVI: St. Thomas WZ2561 162.450, St. John and St. Croix "No NWR Coverage"; Kona: no named transmitter; Kulani Cone corrected | Guam fire rating/watch, VIFEMS burn ban, Maui Red Flag text (all V-x) |

Not touched by this sweep (no flagged NWR/park gaps in the brief): #1, #2, #3, #5. Consolidated open items for Sir: BIOME-SIR-DECISION-SHEET-2026-12-21.md.

