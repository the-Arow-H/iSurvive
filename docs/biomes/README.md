# iSurvive global biome field supplements (DRAFT)

> ## NOT MEDICAL ADVICE — AWAITING SIR CLINICAL LAST-LOOK
> These are **non-clinical field-operations supplements** (terrain, weather, water-source mechanics, shelter/gear mechanics, fire logistics, navigation, radio). They contain no first-aid, medical, treatment, or foraging content. For any injury or illness call 911 or your local emergency number.
> **Do not ship or merge** until Sir has done the clinical last-look and stamped the license decisions.

Draft v0.1 · 2026-12-21 · Apache-2.0 text (original paraphrase of US federal / public-domain sources).

## Index (12 terrestrial biomes, 58,048 words total)

| # | Biome | Coverage | Words | WMM2025 helper |
|---|-------|----------|------:|----------------|
| 1 | [Eastern Temperate Forest](BIOME-APPALACHIAN-DRAFT-2026-12-21.md) | WNC / Blue Ridge / Southern Appalachians | 4,888 | `tools/wmm/wmm_declination_check.py` |
| 2 | [Hot Arid Desert](BIOME-HOT-DESERT-SW-DRAFT-2026-12-21.md) | Sonoran / Mojave / Chihuahuan | 7,166 | `tools/wmm/wmm_sw_desert_check.py` |
| 3 | [Temperate Coniferous & Coastal Rainforest](BIOME-PNW-RAINFOREST-DRAFT-2026-12-21.md) | Olympic Peninsula, Cascades, OR/WA coast | 4,488 | `tools/wmm/wmm_pnw_check.py` |
| 4 | [Alpine / High-Mountain](BIOME-ALPINE-ROCKIES-SIERRA-DRAFT-2026-12-21.md) | CO Front Range & San Juans, Tetons / N. Rockies, High Sierra | 4,787 | `tools/wmm/wmm_alpine_check.py` |
| 5 | [Temperate Grasslands & Steppe](BIOME-GREAT-PLAINS-DRAFT-2026-12-21.md) | High Plains to Tallgrass Prairie (OK/KS/NE/SD/ND/WY/TX Panhandle) | 4,474 | `tools/wmm/wmm_plains_check.py` |
| 6 | [Boreal Forest / Taiga](BIOME-BOREAL-TAIGA-DRAFT-2026-12-21.md) | Interior Alaska, Yukon, NWT, N. Alberta, NW Ontario, Boundary Waters | 4,424 | `tools/wmm/wmm_boreal_check.py` |
| 7 | [Arctic & Subarctic Tundra](BIOME-ARCTIC-TUNDRA-DRAFT-2026-12-21.md) | Alaska North Slope, Seward Peninsula, Arctic Canada, coastal Greenland | 4,640 | `tools/wmm/wmm_arctic_check.py` |
| 8 | [Mediterranean & Chaparral](BIOME-MEDITERRANEAN-CHAPARRAL-DRAFT-2026-12-21.md) | Coastal California (Bay Area to San Diego) plus global analogs | 4,559 | `tools/wmm/wmm_med_check.py` |
| 9 | [Subtropical Wetland & Coastal Plain](BIOME-SUBTROPICAL-WETLAND-GULF-DRAFT-2026-12-21.md) | Everglades, Louisiana bayou / Atchafalaya, Texas and Gulf coast, SE coastal plain | 4,667 | `tools/wmm/wmm_gulf_check.py` |
| 10 | [Cold Desert & High-Desert Basin](BIOME-COLD-DESERT-GREAT-BASIN-DRAFT-2026-12-21.md) | Great Basin (NV/UT/E. OR/S. ID), Colorado Plateau, Wyoming Basin | 4,569 | `tools/wmm/wmm_cold_desert_check.py` |
| 11 | [Tropical Moist Rainforest](BIOME-TROPICAL-RAINFOREST-DRAFT-2026-12-21.md) | El Yunque (PR), windward Hawaiʻi, American Samoa, global analogs | 4,678 | `tools/wmm/wmm_trop_rainforest_check.py` |
| 12 | [Tropical Savanna & Monsoon](BIOME-TROPICAL-SAVANNA-MONSOON-DRAFT-2026-12-21.md) | Guam / N. Marianas, St. John (USVI), leeward Hawaiʻi, global analogs | 4,708 | `tools/wmm/wmm_savanna_monsoon_check.py` |

Word counts are `wc -w` of the files as committed here.

## Companion files

- [GLOBAL-BIOME-PLAN-2026-12-21.md](GLOBAL-BIOME-PLAN-2026-12-21.md) — biome plan, usage benchmarks, verification-sweep results (2,706 words).
- [BIOME-SIR-DECISION-SHEET-2026-12-21.md](BIOME-SIR-DECISION-SHEET-2026-12-21.md) — consolidated clinical / licensing / comms / rules / hardware decisions `D-01`–`D-26` for Sir (1,634 words).

## Source tag legend

Every factual line in a biome file carries one tag:

- **[V]** verified against a US federal / public-domain source (the source ID maps to the file's source list).
- **[C]** computed by us from federal data (method stated; WMM2025 scripts live in `tools/wmm/`).
- **[E]** editorial mechanics, no federal source found; a hypothesis until field-tested.
- **[M]** depends on your device maker's manual.

`[V-x]` marks a claim still flagged for a pre-ship re-check.

## WMM2025 helper scripts

`tools/wmm/wmm_*_check.py` implement the NOAA/NCEI World Magnetic Model 2025 (degree 12) from `tools/wmm/data/WMM2025COF/WMM.COF`. Each script first validates itself against NOAA's published `WMM2025_TEST_VALUES.txt`, then prints declination/dip for its biome's hubs. Run from anywhere: `python3 tools/wmm/wmm_pnw_check.py`.

Tests: `pytest tests/test_biome_supplements.py` (stdlib only).
