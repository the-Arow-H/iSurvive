# Supplier quote sheet

RFQ and costing worksheet for the stamped Hero launch SKU `ISV-PD-PANEL`. Fill every blank from a real supplier quote. This sheet invents no dollars.

Every catalog dollar on the storefront remains an **illustrative retail snapshot (2026-12-21), pending wholesale quotes**. Those snapshots do not replace supplier quotes.

Estimated Stripe fees used by `python -m isurvive quote-check` are **2.9% + $0.30**. That rate is a costing estimate, not a quoted contract.

Launch source of truth: [`catalog.json`](catalog.json) and [`kit.html`](kit.html). Legacy estimate SKUs in `kits/catalog.json` stay for simulator and costing tests.

`K-07` (wholesale RFQs) and `K-08` (buy 1 Hero unit) stay gated until Sir stamps them. Nothing on this sheet authorizes a purchase, a live listing, or a Stripe charge.

## Hero vendor verification (`ISV-PD-PANEL`)

Tick each box only after reading the vendor page or a written quote.

- [ ] **(a)** Confirm the `$89.99` sale price versus the `$179.99` list price. Record which figure a wholesale quote actually uses.
- [ ] **(b)** Resolve the vendor copy conflict `PD 60W` versus `PD3.0 max 45W`. Record the confirmed USB-C PD rating before any live listing.

| Field | Quote / confirmation | Vendor | Date | Notes |
| --- | --- | --- | --- | --- |
| Hero unit wholesale or confirmed retail | | | | Snapshot on file: `$89.99` sale / `$179.99` list |
| Confirmed PD rating | | | | Copy conflict: `PD 60W` vs `PD3.0 max 45W` |
| Inbound freight on the Hero unit | | | | |

## `not_quoted_tbd` lines

These names match `docs/kit/catalog.json` `meta.not_quoted_tbd`. Leave the quote column empty until a supplier writes a number.

| Catalog line | What to request | Quote | Unit | Vendor | Date | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| wholesale/bulk discounts | Wholesale or bulk discount off the Hero unit (and any later PARK SKU Sir unshelves) | | | | | |
| outbound shipping boxes | Outbound boxes and postage / outbound shipping boxes for one Hero order | | per order | | | |
| kitting labor | Kitting labor to pack one Hero order | | 30 minutes per order | | | 30-minute pack-time placeholder until a real pack is timed; minutes only, no dollar value |
| Sir minutes per order | Sir minutes per order, converted to a landed labor amount only after Sir sets a rate | | per order | | | |
| printed insert card | Printed insert card | | per order | | | |
| thermal labels | Thermal labels | | per order | | | |
| return/warranty reserve | Return/warranty reserve per order | | per order | | | |
| sales tax | Sales tax on inbound goods, if a registration requires collecting or paying it | | | | | Do not enable Stripe Tax until a registration exists |
| Stripe Tax fee | Stripe Tax fee, if Tax is later enabled | | per order | | | |
| AI/token cost | AI/token cost attributable to one order, if Sir wants it in landed cost | | per order | | | |
| global-needle compass | Global-needle compass, if it is added to the Hero pack | | per unit | | | |

## Landed-cost rollup (fill after quotes)

Add quoted amounts in dollars. Leave a cell blank when the line is still TBD. Do not paste a guess.

| Component | Amount (USD) | Source |
| --- | --- | --- |
| Hero unit (quoted) | | |
| `--inbound` | | |
| `--packaging` | | outbound shipping boxes, printed insert card, thermal labels |
| `--outbound` | | postage |
| `--labor` | | kitting labor + Sir minutes per order |
| `--reserve` | | return/warranty reserve |
| `--tax` | | sales tax + Stripe Tax fee, only after a registration |
| **Total landed** | | sum of the rows above |

Wholesale/bulk discounts reduce the Hero unit quote. AI/token cost and a global-needle compass, if quoted, add into `--labor` or the Hero unit line and must be named in Notes.

## Run `quote-check` after quotes arrive

Plain floor is `ceil(landed / 0.70)`. The stamped list-price rule is the Stripe fee-inclusive ceil floor. Pass `--price` to test a candidate list price.

```bash
python -m isurvive quote-check \
  --sku ISV-PD-PANEL \
  --landed <quoted-hero-dollars> \
  --inbound <quoted-inbound-dollars> \
  --packaging <quoted-packaging-dollars> \
  --outbound <quoted-outbound-dollars> \
  --labor <quoted-labor-dollars> \
  --reserve <quoted-reserve-dollars> \
  --tax <quoted-tax-dollars> \
  --price <candidate-list-dollars>
```

`--landed` and every add-on flag take a dollar string parsed with `Decimal`. `--landed-cents` is the integer-cent alternative for the Hero unit alone. Omitted add-ons default to `0`. `--json` prints machine-readable output.

Illustrative snapshot check (catalog figures, pending wholesale quotes):

```bash
python -m isurvive quote-check --sku ISV-PD-PANEL --landed 89.99 --price 134.99
```

That snapshot run is a math check. Replace `89.99` with the wholesale quote before any live listing.
