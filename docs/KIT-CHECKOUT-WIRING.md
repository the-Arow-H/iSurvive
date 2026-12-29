# Kit checkout wiring (Variant A)

Static `docs/kit/kit.html` reads `stripe_payment_link_url` from `docs/kit/catalog.json`. Git keeps that field `null`. Never commit a live Stripe URL or secret.

K-06 sandbox account `acct_1UprfxBPiGJMkn1J` (`iSurvive sandbox`, test-mode only, `charges_enabled: false`) is set up. `$ISURVIVE_STRIPE_TEST_SECRET_KEY` stays in the owner's Vault and never in git. A test-mode `ISV-PD-PANEL` Payment Link was created 2026-12-23 outside git; do not commit that URL.

Hero list price is stamped at **$134.99**. Every catalog dollar remains an illustrative retail snapshot (2026-12-21), pending wholesale quotes.

## 5-step checklist

1. Recompute the Hero floor: `python -m isurvive.kit_pricing --landed 89.99`. Confirm plain floor `$128.56` and fee-inclusive ceil floor `$134.57`. Confirm stamped list `$134.99` is at or above `$134.57`.
2. After K-06, create a **test-mode** Stripe Payment Link for `ISV-PD-PANEL` at `$134.99`. Copy only the Payment Link URL. Do not copy secret keys, publishable keys, or a live-mode URL into this repo.
3. Paste that URL into `docs/kit/catalog.json` at `meta.stripe_payment_link_url` (leave item-level URLs `null` unless the Hero row is the one you intend to sell). Keep the committed default `null` until you are wiring a local or test host.
4. Open `docs/kit/kit.html` from the same folder. With a valid `https` Payment Link URL the Hero buy control enables. With `null` or an empty value it stays disabled and reads **Checkout opening soon — test-mode wiring ready**. Self-source BOM and specs stay visible either way. PARK rows stay unsellable.
5. Re-run `python -m isurvive.kit_pricing --landed 89.99`, `python -m isurvive margin`, `python -m isurvive kit-check`, and `pytest -q`. For a local test preview of a pasted test-mode Payment Link, re-run `python -m isurvive kit-check --allow-test-url`. Enable checkout only after the fee-inclusive ceil floor still clears. Revert the URL to `null` before commit unless a later stamp explicitly allows a committed test-mode link.

## Hosting

GitHub Pages terms do not allow using Pages to run an online business or e-commerce site. Serve this storefront from a host that permits commercial use, and deploy it manually. `python -m isurvive kit-check --require-stripe-site` must pass before that public address is given to Stripe. No commercial host is chosen in this note.
