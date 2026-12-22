from __future__ import annotations

import json
import re
from decimal import ROUND_CEILING, Decimal
from pathlib import Path

import pytest

from isurvive.kit_pricing import (
    clears_min_margin,
    dollars_to_cents,
    fee_inclusive_floor_cents,
    main,
    net_margin_ratio,
    plain_floor_cents,
    rollup_bundle,
    stripe_fee_cents,
    validate_sku_record,
)

# Inline fixtures from KIT-COSTING-2026-12-21. catalog.json is not read.
HERO_PANEL_LANDED_CENTS = 8999  # $89.99 FlexSolar A60
CORE_KIT_ITEMS = (
    {"sku": "ISV-PD-PANEL", "landed": "89.99"},
    {"sku": "ISV-PD-BANK", "landed": "59.99"},
    {"sku": "ISV-CABLE-POUCH", "landed": "25.09"},
    {"sku": "ISV-BRAIN-SBC", "landed": "379.97"},
    {"sku": "ISV-MOLLE", "landed": "44.95"},
    {"sku": "ISV-FIELD-CARDS", "landed": "2.49"},
)
CORE_KIT_LANDED_CENTS = 60248  # $602.48
ENTRY_KIT_LANDED_CENTS = 33761  # $337.61
PRO_KIT_LANDED_CENTS = 114544  # $1145.44


def test_plain_floor_matches_locked_ceil_rule():
    assert plain_floor_cents(70) == 100
    assert plain_floor_cents(0) == 0
    assert plain_floor_cents(HERO_PANEL_LANDED_CENTS) == 12856  # $128.56
    assert plain_floor_cents(CORE_KIT_LANDED_CENTS) == 86069  # $860.69
    assert Decimal(12856) >= Decimal(8999) / Decimal("0.70")


def test_hero_panel_and_core_kit_fee_inclusive_floors():
    assert fee_inclusive_floor_cents(HERO_PANEL_LANDED_CENTS) == 13457  # $134.57
    assert fee_inclusive_floor_cents(CORE_KIT_LANDED_CENTS) == 89834  # $898.34
    # Costing note used ROUND_HALF_UP on 1145.44 / 0.70 ($1636.34); locked rule is ceil.
    assert plain_floor_cents(ENTRY_KIT_LANDED_CENTS) == 48230  # $482.30
    assert fee_inclusive_floor_cents(ENTRY_KIT_LANDED_CENTS) == 50360  # $503.60
    assert plain_floor_cents(PRO_KIT_LANDED_CENTS) == 163635  # ceil($1636.3428..)
    assert fee_inclusive_floor_cents(PRO_KIT_LANDED_CENTS) == 170752  # $1707.52


def test_stripe_fee_half_up_matches_costing_note_at_plain_floor():
    assert stripe_fee_cents(12856) == 403  # $4.03 on $128.56
    assert stripe_fee_cents(86069) == 2526  # $25.26 on $860.69
    hero_plain = plain_floor_cents(HERO_PANEL_LANDED_CENTS)
    contrib = hero_plain - HERO_PANEL_LANDED_CENTS - stripe_fee_cents(hero_plain)
    assert contrib == 3454  # $34.54
    core_plain = plain_floor_cents(CORE_KIT_LANDED_CENTS)
    core_contrib = core_plain - CORE_KIT_LANDED_CENTS - stripe_fee_cents(core_plain)
    assert core_contrib == 23295  # $232.95


def test_fee_inclusive_floor_clears_thirty_percent_after_stripe():
    for landed in (
        0,
        1,
        6,
        8,
        100,
        HERO_PANEL_LANDED_CENTS,
        CORE_KIT_LANDED_CENTS,
        500_000,
    ):
        price = fee_inclusive_floor_cents(landed)
        fee = stripe_fee_cents(price)
        net = price - landed - fee
        assert price > 0
        assert Decimal(net) / Decimal(price) >= Decimal("0.30")
        assert clears_min_margin(price, landed)


@pytest.mark.parametrize(
    "landed_cents",
    list(range(100, 500_001, 100))  # $1.00 .. $5,000.00 step $1
    + [101, 199, 8999, 60248, 114544, 250_00, 1_00],
)
def test_cent_level_invariant_from_one_dollar_to_five_thousand(landed_cents: int):
    price = fee_inclusive_floor_cents(landed_cents)
    ratio = net_margin_ratio(price, landed_cents)
    assert ratio >= Decimal("0.30")
    # Algebraic identity with the rounded fee still has to hold at the cent floor.
    fee = stripe_fee_cents(price)
    assert (Decimal(price - landed_cents - fee) / Decimal(price)) >= Decimal("0.30")


def test_half_up_rounding_can_require_a_one_cent_bump():
    # Continuous ceil alone leaves these under 30% after half-up Stripe fees.
    for landed in (6, 8):
        algebraic = int(
            ((Decimal(landed) + Decimal(30)) / Decimal("0.671")).to_integral_value(
                rounding=ROUND_CEILING
            )
        )
        assert not clears_min_margin(algebraic, landed)
        price = fee_inclusive_floor_cents(landed)
        assert price == algebraic + 1
        assert clears_min_margin(price, landed)
        assert not clears_min_margin(price - 1, landed)


def test_plain_floor_is_never_above_fee_inclusive_floor():
    for landed in (0, 1, 99, 100, 8999, 60248, 500_000):
        assert fee_inclusive_floor_cents(landed) >= plain_floor_cents(landed)


def test_zero_fees_make_fee_inclusive_floor_equal_plain_floor():
    for landed in (0, 70, 8999, 60248):
        assert fee_inclusive_floor_cents(
            landed, pct_fee=Decimal("0"), fixed_fee_cents=0
        ) == plain_floor_cents(landed)


def test_ceil_formula_matches_costing_note_even_when_one_cent_below_also_clears():
    # Continuous ceiling is the documented fee-inclusive floor. Half-up Stripe
    # rounding can make the previous cent also clear 30%; we still publish ceil.
    assert fee_inclusive_floor_cents(HERO_PANEL_LANDED_CENTS) == 13457
    assert clears_min_margin(13456, HERO_PANEL_LANDED_CENTS)
    assert fee_inclusive_floor_cents(CORE_KIT_LANDED_CENTS) == 89834
    assert clears_min_margin(89833, CORE_KIT_LANDED_CENTS)


def test_rejects_negative_zero_price_and_float_inputs():
    with pytest.raises(ValueError):
        plain_floor_cents(-1)
    with pytest.raises(TypeError):
        plain_floor_cents(89.99)  # type: ignore[arg-type]
    with pytest.raises(TypeError):
        dollars_to_cents(89.99)
    with pytest.raises(ValueError):
        dollars_to_cents("89.999")
    with pytest.raises(ValueError):
        fee_inclusive_floor_cents(-5)
    with pytest.raises(ValueError):
        stripe_fee_cents(-1)


def test_fee_plus_margin_guard():
    with pytest.raises(ValueError, match="pct_fee must be < 1 - min_margin"):
        fee_inclusive_floor_cents(
            8999, min_margin=Decimal("0.30"), pct_fee=Decimal("0.70")
        )
    with pytest.raises(ValueError, match="pct_fee must be < 1 - min_margin"):
        fee_inclusive_floor_cents(
            8999, min_margin=Decimal("0.30"), pct_fee=Decimal("0.71")
        )
    with pytest.raises(ValueError):
        plain_floor_cents(100, min_margin=Decimal("1"))
    with pytest.raises(ValueError):
        plain_floor_cents(100, min_margin=Decimal("-0.01"))
    with pytest.raises(TypeError):
        plain_floor_cents(100, min_margin=0.30)  # type: ignore[arg-type]


def test_core_kit_rollup_matches_costing_note():
    rollup = rollup_bundle(CORE_KIT_ITEMS)
    assert rollup.landed_cents == CORE_KIT_LANDED_CENTS
    assert rollup.plain_floor_cents == 86069
    assert rollup.fee_inclusive_floor_cents == 89834
    assert rollup.stripe_fee_at_plain_floor_cents == 2526
    assert rollup.net_after_fee_at_plain_floor_cents == 23295
    assert rollup.price_cents == 89834
    assert rollup.net_contribution_margin >= Decimal("0.30")
    sale_at_plain = rollup_bundle(CORE_KIT_ITEMS, price_cents=86069)
    assert sale_at_plain.stripe_fee_cents == 2526
    assert sale_at_plain.net_contribution_cents == 23295
    # Plain floor is 30% gross, then Stripe takes a bite, so net is under 30%.
    assert sale_at_plain.net_contribution_margin < Decimal("0.30")


def test_hero_panel_rollup():
    rollup = rollup_bundle([{"landed_cents": HERO_PANEL_LANDED_CENTS}])
    assert rollup.landed_cents == 8999
    assert rollup.plain_floor_cents == 12856
    assert rollup.fee_inclusive_floor_cents == 13457
    assert rollup.stripe_fee_at_plain_floor_cents == 403
    assert rollup.net_contribution_margin >= Decimal("0.30")


def test_validate_sku_record_accepts_verified_quote_and_quiet_estimate():
    verified = validate_sku_record(
        {
            "sku": "ISV-PD-PANEL",
            "quote_status": "verified_vendor_quote",
            "vendor": "FlexSolar",
            "source_url": "https://flexsolarenergies.com/products/flexsolar%c2%ae-a60-solar-panel-charger-60w",
            "verified_date": "2026-12-21",
            "checkout_enabled": True,
        }
    )
    assert verified.ok
    estimate = validate_sku_record(
        {
            "sku": "ISV-PD-PANEL",
            "quote_status": "estimate",
            "checkout_enabled": False,
        }
    )
    assert estimate.ok
    bare_estimate = validate_sku_record({"quote_status": "estimate"})
    assert bare_estimate.ok


def test_validate_sku_record_rejects_checkout_on_estimate():
    result = validate_sku_record(
        {
            "sku": "ISV-FK-01",
            "quote_status": "estimate",
            "checkout_enabled": True,
            "landed_cents": 54400,
        }
    )
    assert not result.ok
    assert any("checkout_enabled" in err for err in result.errors)


def test_validate_sku_record_rejects_verified_quote_missing_url_or_date():
    missing_url = validate_sku_record(
        {
            "quote_status": "verified_vendor_quote",
            "vendor": "FlexSolar",
            "verified_date": "2026-12-21",
        }
    )
    assert not missing_url.ok
    missing_date = validate_sku_record(
        {
            "quote_status": "verified_vendor_quote",
            "vendor": "FlexSolar",
            "source_url": "https://example.com/panel",
        }
    )
    assert not missing_date.ok
    http_url = validate_sku_record(
        {
            "quote_status": "verified_vendor_quote",
            "vendor": "FlexSolar",
            "source_url": "http://example.com/panel",
            "verified_date": "2026-12-21",
        }
    )
    assert not http_url.ok
    bad_date = validate_sku_record(
        {
            "quote_status": "verified_vendor_quote",
            "vendor": "FlexSolar",
            "source_url": "https://example.com/panel",
            "verified_date": "2026-02-30",
        }
    )
    assert not bad_date.ok
    missing_vendor = validate_sku_record(
        {
            "quote_status": "verified_vendor_quote",
            "vendor": "  ",
            "source_url": "https://example.com/panel",
            "verified_date": "2026-12-21",
        }
    )
    assert not missing_vendor.ok


def test_validate_sku_record_rejects_unknown_status():
    result = validate_sku_record({"quote_status": "quoted"})
    assert not result.ok


def test_cli_landed_prints_plain_and_fee_inclusive_floors(capsys: pytest.CaptureFixture[str]):
    assert main(["--landed", "89.99"]) == 0
    out = capsys.readouterr().out
    assert "plain_floor: $128.56" in out
    assert "fee_inclusive_floor: $134.57" in out


def test_cli_bundle_json(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    path = tmp_path / "core-kit.json"
    path.write_text(json.dumps({"items": list(CORE_KIT_ITEMS)}), encoding="utf-8")
    assert main(["--bundle-json", str(path)]) == 0
    out = capsys.readouterr().out
    assert "landed: $602.48" in out
    assert "plain_floor: $860.69" in out
    assert "fee_inclusive_floor: $898.34" in out


def test_cli_rejects_bad_landed(capsys: pytest.CaptureFixture[str]):
    assert main(["--landed", "-1"]) == 2
    err = capsys.readouterr().err
    assert "error:" in err


CATALOG_PATH = Path(__file__).resolve().parents[1] / "docs" / "kit" / "catalog.json"
KIT_HTML_PATH = Path(__file__).resolve().parents[1] / "docs" / "kit" / "kit.html"
DISCLOSURE = "illustrative retail snapshot (2026-12-21), pending wholesale quotes"
HERO_SKU = "ISV-PD-PANEL"
PARK_SKUS = (
    "ISV-PD-BANK",
    "ISV-CABLE-POUCH",
    "ISV-BRAIN-SBC",
    "ISV-MOLLE",
    "ISV-FIELD-CARDS",
    "ISV-KIT-ENTRY",
    "ISV-KIT-CORE",
    "ISV-KIT-PRO",
)
LIVE_STRIPE_URL = re.compile(
    r"https://(?:buy|checkout)\.stripe\.com/\S+",
    re.I,
)


def _load_kit_catalog() -> dict:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def test_catalog_json_matches_kit_pricing_floors():
    cat = _load_kit_catalog()
    priced = 0
    for item in cat["items"]:
        landed = item["landed_cost_cents"]
        if landed is None:
            continue
        priced += 1
        assert item["plain_floor_cents"] == plain_floor_cents(landed), item["sku"]
        assert item["fee_inclusive_floor_cents"] == fee_inclusive_floor_cents(landed), item["sku"]
        price = item["proposed_retail_cents"]
        assert price >= item["fee_inclusive_floor_cents"], item["sku"]
        assert clears_min_margin(price, landed), item["sku"]
        for variant in item.get("variants") or []:
            v_landed = variant["landed_cost_cents"]
            assert variant["plain_floor_cents"] == plain_floor_cents(v_landed)
            assert variant["fee_inclusive_floor_cents"] == fee_inclusive_floor_cents(v_landed)
    assert priced == 9
    pro = next(item for item in cat["items"] if item["sku"] == "ISV-KIT-PRO")
    assert pro["plain_floor_cents"] == 163635
    assert plain_floor_cents(114544) == 163635


def test_catalog_hero_stamped_price_clears_fee_inclusive_ceil_floor():
    cat = _load_kit_catalog()
    hero = next(item for item in cat["items"] if item["sku"] == HERO_SKU)
    assert hero["landed_cost_cents"] == 8999
    assert hero["plain_floor_cents"] == 12856
    assert hero["fee_inclusive_floor_cents"] == 13457
    assert hero["list_price_cents"] == 13499
    assert hero["proposed_retail_cents"] == 13499
    assert hero["list_price_cents"] >= fee_inclusive_floor_cents(8999)
    assert clears_min_margin(13499, 8999)
    assert stripe_fee_cents(13499) == 421
    net = 13499 - 8999 - stripe_fee_cents(13499)
    assert net == 4079
    assert hero["net_after_fee_at_proposal_cents"] == 4079
    ratio = net_margin_ratio(13499, 8999)
    assert f"{ratio:.2%}" == "30.22%"


def test_catalog_hero_only_launch_and_park_flags():
    cat = _load_kit_catalog()
    assert cat["meta"]["launch_scope"] == "hero_only"
    assert cat["meta"]["hero_sku"] == HERO_SKU
    launch = [item["sku"] for item in cat["items"] if item.get("launch_status") == "LAUNCH"]
    assert launch == [HERO_SKU]
    by_sku = {item["sku"]: item for item in cat["items"]}
    assert by_sku[HERO_SKU]["launch_scope"] is True
    for sku in PARK_SKUS:
        assert by_sku[sku]["launch_status"] == "PARK"
        assert by_sku[sku]["launch_scope"] is False


def test_catalog_illustrative_snapshot_notice_and_empty_payment_link():
    cat = _load_kit_catalog()
    html = KIT_HTML_PATH.read_text(encoding="utf-8")
    catalog_text = CATALOG_PATH.read_text(encoding="utf-8")
    assert cat["meta"]["price_disclosure"] == DISCLOSURE
    assert DISCLOSURE in catalog_text
    assert DISCLOSURE in html
    assert cat["meta"]["stripe_payment_link_url"] is None
    for item in cat["items"]:
        assert item["price_disclosure"] == DISCLOSURE
        assert item["stripe_payment_link_url"] is None
    assert "sale price (list $179.99)" in catalog_text
    assert "PD 60W vs PD3.0 max 45W" in catalog_text
    assert "sale price (list $179.99)" in html
    assert "PD 60W vs PD3.0 max 45W" in html


def test_no_live_stripe_urls_committed_in_kit_storefront():
    for path in (CATALOG_PATH, KIT_HTML_PATH):
        text = path.read_text(encoding="utf-8")
        assert LIVE_STRIPE_URL.search(text) is None, path
        assert "cs_live_" not in text
        assert "sk_live_" not in text
        assert "sk_test_" not in text
