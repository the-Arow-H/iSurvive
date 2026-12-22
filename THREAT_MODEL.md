# Threat model (Phase 0)

Status date: 2026-12-21. This document covers the public `iSurvive` tree on `main` plus the Phase 0 simulators and the hash-checked knowledge loader. It is not a certification.

Every control below is labeled **implemented** or **design intent**. **implemented** means the control exists in this repository and is covered by tests or a documented CLI. **design intent** means the control is named so it is not forgotten; it is not built.

The mesh relay and the bad-actor detector print `SIMULATED`. They do not run on radios, watches, or a live mesh.

## Assets

| Asset | Why it matters |
| --- | --- |
| `operator/knowledge/*.md` | Field-kit notes the hub retrieves. Tampered notes can send a user the wrong procedure. |
| Local hub (`python -m isurvive serve`) | Serves catalog, operator, and kit pages on the machine in front of the user. |
| Kit catalog and margin rule | Public prices and the `price >= landed / 0.70` floor. |
| Future offline mesh identity | Not built. Listed because Phase 1 plans talk about radios and wipe. |
| Source tree and license | Apache-2.0. GPL or custom-licensed upstream code must not be copied in. |

## Adversaries

| Adversary | Capability assumed |
| --- | --- |
| Offline tamperer | Can edit files on a disk, SD card, or cloned tree while the device is unattended. |
| Mesh nuisance | Can inject, replay, or flood packets on a shared radio channel. Phase 0 models this only in simulation. |
| Nearby observer | Can watch radios or a screen. No field radio exists in this repo yet. |
| Person who takes the device | Duress or capture: can hold the hardware and try PINs, dumps, or a wipe. |
| Supply-chain / license mix-up | Can introduce GPL firmware, copyleft libraries, or custom-licensed stacks into an Apache-2.0 tree. |
| Prompt or note injector | Can put hostile text into operator notes. The hub already tells operators to keep personal data out. |

## Controls

| Threat | Control | Label |
| --- | --- | --- |
| Offline tampering of `operator/knowledge/*.md` | SHA-256 hash-checked loader (`isurvive.simulators.knowledge_loader`) refuses modified, missing, or unexpected files | **implemented** |
| Hub still loads knowledge without the hash check | Wire `situation.load_modules()` through the hash-checked loader | **design intent** |
| Hash-checked files replaced together with a rewritten `SHA256SUMS` | Digital signatures or an out-of-band published manifest hash | **design intent** |
| Replay floods on a mesh | Sliding-window duplicate counter in the **SIMULATED** bad-actor detector | **implemented** (simulator only) |
| Forged hop counts | Detector checks `hop_count` against path length and prior observations | **implemented** (simulator only) |
| Malformed or spoofed relay packets | Detector checks required fields, sender vs path tip, neighbor set, unknown nodes, loops | **implemented** (simulator only) |
| Live mesh rate limits and drop rules | Enforce detector findings on a real radio stack | **design intent** |
| Mesh denial of service | TTL, per-node dedup, store queue limit in the **SIMULATED** relay | **implemented** (simulator only) |
| Duress / device capture | PIN, duress wipe, Ghost mode | **design intent** |
| Tracking via radios or cloud | No cloud on the core path; no field radio in this tree | **design intent** for radios; hub is local by **implemented** default bind `127.0.0.1` |
| AI injection through operator notes | Hub disclaimer; notes are not written to disk | **implemented** as a local-only briefing path; sandboxed confirmations are **design intent** |
| Impersonation of a peer | Out-of-band contact verify | **design intent** |
| Ecash fraud | Out of scope for this Phase 0 port. No wallet code is in this tree | **design intent** if a later phase adds payments |
| GPL contamination | Do not vendor Meshtastic, Kiwix, or Briar code. Document and link out only | **implemented** as a repo rule; no GPL sources are present |
| Reticulum AI-training clause | Do not integrate Reticulum. Its custom license is not OSI and restricts AI/ML training use | **implemented** as a do-not-integrate rule |
| Apache-2.0 notice drift | Keep `LICENSE`. Do not relicense this tree to MIT in this Phase 0 work | **implemented** for files this change adds |

## Offline tampering

Anyone who can write the knowledge directory can change a `.md` file. The hash-checked loader recomputes SHA-256 for every `operator/knowledge/*.md` file and compares it to `operator/knowledge/SHA256SUMS`.

The loader refuses the load when:

- a listed file is missing
- a listed file's digest does not match
- an extra `.md` file is present
- any other unexpected file or directory is present (the manifest itself is the only allowed extra name)
- a listed name tries to escape the directory (`..`, absolute paths, separators)
- a knowledge file is a symlink
- the manifest is missing, empty, malformed, or lists a duplicate name

This check is **implemented**. It is hash-checked, not a digital signature. An attacker who can rewrite both the notes and `SHA256SUMS` will pass the check. Publishing or signing the manifest hash is **design intent**.

The existing hub loader in `isurvive/situation.py` still reads `operator/knowledge/*.md` without the hash check. Closing that gap is **design intent**.

## Replay and flooding

A shared mesh channel lets a nearby sender replay a captured packet or spray copies until relays waste battery and airtime.

Phase 0 **implements** this only inside the simulator:

- `mesh_sim` drops a `packet_id` a node has already accepted
- TTL stops unbounded relay
- the store queue has a fixed limit
- `bad_actor_sim` flags a replay flood when the same `packet_id` arrives `replay_threshold` times inside the sliding window
- the same detector flags forged hop counts and malformed or spoofed packets

Live radio rate limits, duty-cycle enforcement, and automatic neighbor quarantine are **design intent**.

## Duress and device capture

A person who holds the device can try to read notes, dump storage, or force a wipe. Phase 0 does not ship a watch, a PIN pad, or a wipe path.

PIN unlock, duress wipe, and Ghost mode are **design intent**. Until those exist, treat any field device as readable by whoever holds it. Do not put personal identifiers or secrets in `operator/knowledge` or in git.

## Upstream supply chain and license risk

This repository is Apache-2.0. Apache-2.0 code may be used in a GPL-3.0 work. GPL-3.0 code may not be copied into this Apache-2.0 tree.

| Upstream | License (as checked for this draft) | Rule in this repo |
| --- | --- | --- |
| Meshtastic firmware | GPL-3.0 | Do not vendor. Link-out or docs only. |
| Kiwix / libkiwix | GPL-3.0 | Do not vendor. |
| Briar | GPL-3.0-or-later | Do not vendor. |
| Reticulum | Custom "Reticulum License": MIT-style text plus harmful-use limits and an AI/ML training-dataset ban. Not OSI. | Do not integrate. |
| Cashu | MIT | Compatible, but this Phase 0 port ships no wallet code. |
| Bitchat | Unlicense | Compatible; not included here. |

GPL contamination is the concrete failure: copying Meshtastic, Kiwix, or Briar sources into `isurvive/` or `simulators/` would relicense or encumber the tree. That is forbidden.

Reticulum's AI-training clause is a second failure: even a "just vendor the stack" copy would pull in a non-OSI license that restricts training use. Default is do not integrate, pending a Sir decision.

No third-party code was added for the Phase 0 simulators. They use the Python standard library only.

## Out of scope

- Clinical pages
- Live LoRa/BLE hardware
- Purchases
- Kit checkout going live
- Claiming that `SIMULATED` output is a field measurement
