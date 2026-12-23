# iSurvive

**Survival Knowledge for the problems you face, on device and interactive to your situation.**

Open field-kit + local-compute stack. Build in public on [@the_Arow_H](https://x.com/the_Arow_H).

**License:** [Apache-2.0](./LICENSE)  
**GitHub:** https://github.com/the-Arow-H/iSurvive  
**Origin:** TBD (remote set by Sir)

## What this is

Practical survival knowledge you can run **on your own device**, adapted to **your** situation — not a feed of generic tips. Kit BOM, dual compute (phone/SBC + local weights), repairable parts, community manual.

Asimov 1 is used as a **pattern** (kit *or* self-source, printed repairable modules, dual compute, own the stack) — **not** a humanoid promise.

## Build order (do not invert)

1. **Kit sales** — SKU, landed cost, photo, checkout, margin (`price ≥ landed / 0.70`)
2. **Dual host** — public git **and** Origin; same SHA after every tag
3. **Free GrokBot template** — Field Kit Operator (Apache-2.0)
4. **Build-in-public** — steward drafts on X; human hits publish

The working list is [`docs/buildout.md`](docs/buildout.md).

## Status

- Dual host: GitHub public; Origin: TBD (remote set by Sir)
- Kit catalog + margin gate live; costing is **estimate** until quoted. **ESTIMATE — NOT A VENDOR QUOTE**
- Stripe checkout when `STRIPE_SECRET_KEY` is set; webhook at `POST /api/stripe/webhook`
- Local hub: Acer Desktop\workspace
- Ollama on Jarvis (smoke model live); Comfy install in progress

## Run the local hub

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python -m isurvive margin
python -m isurvive verify-host
python -m isurvive serve
python -m isurvive biomes list
python -m isurvive biomes search "declination" --limit 10
python -m isurvive biomes show alpine-rockies-sierra --section navigation
python -m isurvive declination --lat 39.739 --lon -104.990 --alt-km 1.609 --date 2026-12-22
python -m isurvive declination --verify
python -m isurvive export-offline --out isurvive-offline.html
```

The static landing page is [`docs/index.html`](docs/index.html). `export-offline` writes a single airplane-mode HTML file after verifying `operator/knowledge/SHA256SUMS`.

Biome supplements live in [`docs/biomes/`](docs/biomes/). North America flora cards live in [`docs/flora/`](docs/flora/) and fauna pages in [`docs/fauna/`](docs/fauna/), with citations in [`docs/SOURCES-FLORA-FAUNA.md`](docs/SOURCES-FLORA-FAUNA.md). North America first-aid pages live in [`docs/first-aid/`](docs/first-aid/), with citations in [`docs/SOURCES-FIRST-AID.md`](docs/SOURCES-FIRST-AID.md). D-01 clinical last-look on those eight pages was cleared on 2026-12-23. Declination uses the offline NOAA WMM2025 coefficients in [`tools/wmm/data/WMM2025COF/`](tools/wmm/data/WMM2025COF/) and is valid 2025.0–2030.0. These notes are **NOT MEDICAL ADVICE**. Never eat a wild plant on a single identification.

Open http://127.0.0.1:8080

## Kit sales

Source of truth: [`kits/catalog.json`](kits/catalog.json). Worksheet: [`kits/COSTING.md`](kits/COSTING.md). Photos: [`kits/photos/`](kits/photos/).

```text
price_cents >= ceil(landed_cents / 0.70)
```

Self-source skips `kit-only` lines. Do not take a live card while `costing_status` is `estimate`.

**ESTIMATE — NOT A VENDOR QUOTE.** Catalog dollar figures are steward estimates with no vendor quote attached.

## Dual host

| Remote | URL |
| --- | --- |
| `github` | https://github.com/the-Arow-H/iSurvive |
| `origin` | Origin: TBD (remote set by Sir) |

```bash
scripts/push-branch-dual-host.sh
scripts/push-tag-dual-host.sh v0.1.0
python -m isurvive verify-host
```

## Field Kit Operator (free GrokBot template)

[`operator/grokbot/FIELD_KIT_OPERATOR.md`](operator/grokbot/FIELD_KIT_OPERATOR.md) — Apache-2.0. Paste into a GrokBot. It drafts; it does not publish.

## Build in public

Steward drafts: [`drafts/x/`](drafts/x/). Human hits publish on X.

## Contributing

Issues and PRs welcome. Keep medical / personal data out of this tree. See [CONTRIBUTING.md](CONTRIBUTING.md).
