# Roadmap

License: Apache-2.0. This file is honest about what is in the repository versus what is only planned.

Phase 0 simulators print `SIMULATED`. They are software models, not hardware bring-up.

## Built now

On `main` before this Phase 0 draft:

- Local hub, kit catalog, margin floor `price >= landed / 0.70`
- Operator knowledge modules under `operator/knowledge/`
- Dual-host tag verify helper

Added by the Phase 0 draft (not merged until review):

- **SIMULATED** multi-hop mesh relay with TTL, packet loss, battery drain, dedup, and store-and-forward
- **SIMULATED** bad-actor detector for replay floods, forged hop counts, and malformed or spoofed relay packets
- Hash-checked SHA-256 loader for `operator/knowledge/*.md`
- `THREAT_MODEL.md`, `SECURITY.md`, `ROADMAP.md`, `BOM.md`

Not built:

- T-Watch or any other radio hardware (nothing purchased, nothing flashed)
- Meshtastic firmware in this tree (GPL-3.0; do not vendor)
- Cashu wallet or Cashu simulator
- Digitally signed knowledge (the loader is hash-checked only)
- PIN / duress wipe
- Live mesh deployment
- Kit sales as a completed money path (public catalog figures exist; vendor quotes are not in this tree)

## Phases

### Phase 0 — docs + simulators

Target: docs, **SIMULATED** mesh and bad-actor tools, hash-checked knowledge load.

Hardware line from the earlier Phase 0 note (T-Watch S3 LoRa 915 MHz + solar strap) stays unbought. See [`BOM.md`](BOM.md): `ESTIMATE — DO NOT BUY UNTIL SIR LOCKS SPEND`.

Cashu simulation was named in the older Phase 0 list. This port skips wallet code.

### Phase 1 — anti-abuse + duress wipe

**design intent.** Live rate limits, replay handling on a real radio, PIN, duress wipe. Bitchat may be studied (Unlicense). No Cashu wallet in this plan until Sir asks for one.

### Phase 2 — field power + stronger knowledge integrity

**design intent.** Solar field test only after spend is locked. Stronger knowledge integrity means an out-of-band published manifest hash. SHA-256 remains a hash check, not a signature. One climate adapter for operator notes.

### Phase 3 — kits

**design intent.** Kits after a real landed cost. Build order on `main` still starts with kit sales rules already in the hub. This roadmap does not authorize purchases, ads, or live checkout.

## Rules that do not move

- Apache-2.0 for this repository
- No GPL code vendored
- No Reticulum integration (custom license, AI-training clause)
- No clinical pages in this Phase 0 track
- Agents draft; humans merge
