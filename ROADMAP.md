# Roadmap

License: Apache-2.0. This file is honest about what is in the repository versus what is only planned.

Status: `main` after PRs #4–#21. PR #3 is closed; its branch `cursor/na-field-guide-v01-ad55` is archived. Flora and fauna from that work were ported under Apache-2.0. The eight first-aid pages from that archive are ported under Apache-2.0 after D-01 clinical last-look on 2026-12-23.

Phase 0 simulators print `SIMULATED`. They are software models of mesh and bad-actor behavior.

## Built now

On `main`:

- Apache-2.0 license (`LICENSE`)
- Local hub, kit catalog, margin floor `price >= landed / 0.70`
- 11 hash-checked `operator/knowledge/*.md` modules (`operator/knowledge/SHA256SUMS`)
- 12 global non-clinical biome supplements (`docs/biomes/`)
- 16 NA flora + 6 fauna Apache-2.0 field cards (`docs/flora/`, `docs/fauna/`, `docs/SOURCES-FLORA-FAUNA.md`)
- 8 NA first-aid pages, D-01 clinical last-look cleared 2026-12-23 (`docs/first-aid/`, `docs/SOURCES-FIRST-AID.md`)
- Offline NOAA WMM2025 declination CLI (`python -m isurvive declination`)
- Single-file `isurvive export-offline` HTML exporter
- Static `docs/index.html` landing page
- Stamped `K-01`..`K-05` Hero-only storefront (`docs/kit/kit.html`, `docs/kit/catalog.json`). Hero SKU `ISV-PD-PANEL` list price `$134.99` is an illustrative retail snapshot pending wholesale quotes
- K-06 sandbox readiness: separate `iSurvive sandbox` Stripe test-mode account `acct_1UprfxBPiGJMkn1J`, `charges_enabled: false`. A test-mode `ISV-PD-PANEL` Payment Link was created 2026-12-23 outside git. The Payment Link URL and any secret stay out of this tree
- Launch-readiness preflight `python -m isurvive kit-check`
- Clean-room `GROKBOT_STARTER.md` (human publish only)
- **SIMULATED** multi-hop mesh relay with TTL, packet loss, battery drain, dedup, and store-and-forward
- **SIMULATED** bad-actor detector for replay floods, forged hop counts, and malformed or spoofed relay packets
- Hash-checked SHA-256 loader for `operator/knowledge/*.md`
- Dual-host parity scripts. `H-01`: private Origin repo created. `H-02`: seed push awaiting credentials
- `THREAT_MODEL.md`, `SECURITY.md`, `ROADMAP.md`, `BOM.md`
- Dual-host tag verify helper
- Legacy pre-stamp estimate SKUs in `kits/catalog.json` (dated `2026-09-07`) kept for simulator and costing tests. Launch source of truth is `docs/kit/catalog.json`

## Not built / gated

- Live Stripe checkout (`K-07` / `K-08` quotes/purchase, live mode flip)
- Public storefront deployment on a commercial-use host
- Origin seed push (`H-02`)
- T-Watch or any other LoRa radio hardware (nothing purchased, nothing flashed)
- Meshtastic firmware in this tree (GPL-3.0; do not vendor)
- Cashu wallet or Cashu simulator
- Digitally signed knowledge (the loader is hash-checked only)
- PIN / duress wipe
- Live mesh deployment
- Kit sales as a completed money path (illustrative catalog figures exist; vendor quotes are not in this tree)

## Phases

### Phase 0 — docs + simulators

Docs, **SIMULATED** mesh and bad-actor tools, and hash-checked knowledge load are on `main`.

Hardware line from the earlier Phase 0 note (T-Watch S3 LoRa 915 MHz + solar strap) stays unbought. See [`BOM.md`](BOM.md): `ESTIMATE — DO NOT BUY UNTIL SIR LOCKS SPEND`.

Cashu simulation was named in the older Phase 0 list. This port skips wallet code.

### Phase 1 — anti-abuse + duress wipe

**design intent.** Live rate limits, replay handling on a real radio, PIN, duress wipe. Bitchat may be studied (Unlicense). Cashu wallet stays out of this plan until Sir asks for one.

### Phase 2 — field power + stronger knowledge integrity

**design intent.** Solar field test only after spend is locked. Stronger knowledge integrity means an out-of-band published manifest hash. SHA-256 remains a hash check. One climate adapter for operator notes.

### Phase 3 — kits

**design intent.** Kits after a real landed cost. Build order on `main` still starts with kit sales rules already in the hub. Hero launch source of truth is the stamped `docs/kit/` storefront. This roadmap does not authorize purchases, ads, or live checkout.

## Rules that do not move

- Apache-2.0 for this repository
- GPL code stays unvendored
- Reticulum stays out of this tree (custom license, AI-training clause)
- On 2026-12-24 Sir waived pre-ship clinical last-look for iSurvive first-aid and treatment-adjacent content. Review may happen after deployment. NOT MEDICAL ADVICE plus CI and review gates remain.
- Agents draft; humans merge
