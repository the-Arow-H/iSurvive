# Security

## Reporting

Report vulnerabilities through a GitHub private security advisory:

https://github.com/the-Arow-H/iSurvive/security/advisories/new

Do not open a public issue for a vulnerability. Do not send exploit details to a public mailing list.

If the advisory form is unavailable, use the repository Security tab and choose private reporting. There is no separate security mailbox.

## What this tree is

iSurvive on `main` is a local Python hub, kit catalog, and operator notes. Phase 0 adds:

- a **SIMULATED** offline mesh relay (`python -m isurvive.simulators.mesh_sim`)
- a **SIMULATED** bad-actor detector (`python -m isurvive.simulators.bad_actor_sim`)
- a hash-checked loader for `operator/knowledge/*.md` (`python -m isurvive.simulators.knowledge_loader verify`)

The simulators are not a radio stack. The loader is hash-checked. It is not a digital signature.

Read [`THREAT_MODEL.md`](THREAT_MODEL.md) for the full adversary list. Every control there is labeled **implemented** or **design intent**.

## Disaster threats (from the Phase 0 security note)

| Threat | Phase 0 stance |
| --- | --- |
| Impersonation | **design intent**: out-of-band contact verify. Not built. |
| Ecash fraud | Out of this port. No wallet code is included. Multi-mint warnings stay **design intent** if payments are added later. |
| Mesh DoS / replay / flooding | **implemented** only in the **SIMULATED** relay and detector. Live radio limits are **design intent**. |
| Wrench attacks / duress / device capture | **design intent**: PIN and duress wipe. Not built. Assume a captured device is readable. |
| Tracking | Hub binds to localhost by default (**implemented**). Ghost mode and radio silence are **design intent**. |
| AI injection | Operator notes stay on disk as Markdown. The hub does not persist form notes (**implemented**). Sandboxed agent confirms are **design intent**. |
| Offline tampering of knowledge files | Hash-checked SHA-256 manifest (**implemented**). Out-of-band published manifest hash is **design intent**. |
| Supply chain / license | Do not copy GPL-3.0 code (Meshtastic, Kiwix, Briar). Do not integrate Reticulum (custom license, AI-training clause). **implemented** as a repo rule. |

## Day-one controls

The earlier security note listed PIN/duress wipe, rate limits, out-of-band contact verify, multi-mint warnings, sandboxed agent confirms, signed knowledge, Ghost mode, and no cloud on the core path.

Honest status:

| Control | Label |
| --- | --- |
| No cloud required for the core hub path | **implemented** (`127.0.0.1` default) |
| Hash-checked knowledge load | **implemented** (SHA-256 manifest; not a signature) |
| SIMULATED mesh TTL, dedup, store-and-forward | **implemented** |
| SIMULATED replay / forged-hop / malformed detection | **implemented** |
| PIN / duress wipe | **design intent** |
| Live mesh rate limits | **design intent** |
| Out-of-band contact verify | **design intent** |
| Multi-mint warnings | **design intent** (no wallet in this tree) |
| Sandboxed agent confirms | **design intent** |
| Digitally signed knowledge | **design intent** |
| Ghost mode | **design intent** |

## Scope notes

- Keep personal data out of this repository.
- Do not treat `SIMULATED` CLI output as a field test.
- Do not buy prototype radios from figures in [`BOM.md`](BOM.md). Those figures are estimates.
