# Kits

> **Legacy catalog.** `kits/catalog.json` (dated `2026-09-07`) holds pre-stamp estimate SKUs (`ISV-FK-01`, `ISV-CM-01`, and the rest of that set). Those rows stay in this tree so existing simulator and costing tests keep working, including `python -m isurvive margin` and `tests/test_costing.py`.
>
> The stamped `K-01`..`K-05` launch source of truth is [`docs/kit/catalog.json`](../docs/kit/catalog.json) plus [`docs/kit/kit.html`](../docs/kit/kit.html): Hero-only `ISV-PD-PANEL`, list price `$134.99`, fee-inclusive ceil floor. Supplier quotes, when they arrive, go through [`docs/kit/SUPPLIER-QUOTE-SHEET.md`](../docs/kit/SUPPLIER-QUOTE-SHEET.md) and `python -m isurvive quote-check`.

Catalog is `catalog.json`. Drawings in `photos/` stand in until studio shots exist. A SKU needs all of: SKU, landed, photo, checkout, margin.

**ESTIMATE — NOT A VENDOR QUOTE.** Dollar figures in `catalog.json` are steward estimates until a vendor quote is pasted.

Process: `P` printed polymer, `X` off-the-shelf.

```bash
python -m isurvive catalog
python -m isurvive margin
```
