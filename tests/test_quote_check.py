"""Supplier quote-check CLI, Decimal money parsing, and quote-sheet coverage."""

from __future__ import annotations

import json
from decimal import Decimal
from pathlib import Path

import pytest

from isurvive.cli import main as cli_main
from isurvive.kit_pricing import (
    fee_inclusive_floor_cents,
    plain_floor_cents,
    stripe_fee_cents,
)
from isurvive.quote_check import evaluate_quote, main, parse_dollars

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / "docs" / "kit" / "catalog.json"
QUOTE_SHEET = ROOT / "docs" / "kit" / "SUPPLIER-QUOTE-SHEET.md"
HERO_LANDED = "89.99"
HERO_LANDED_CENTS = 8999


def test_hero_plain_and_fee_inclusive_floors(capsys: pytest.CaptureFixture[str]):
    assert main(["--landed", HERO_LANDED]) == 0
    out = capsys.readouterr().out
    assert "plain_floor: $128.56" in out
    assert "fee_inclusive_floor: $134.57" in out
    assert "2.9% + $0.30" in out
    assert "Illustrative retail snapshots do not replace supplier quotes." in out
    result = evaluate_quote(landed=HERO_LANDED)
    assert result.total_landed_cents == HERO_LANDED_CENTS
    assert result.plain_floor_cents == 12856
    assert result.fee_inclusive_floor_cents == 13457
    assert result.plain_floor_cents == plain_floor_cents(HERO_LANDED_CENTS)
    assert result.fee_inclusive_floor_cents == fee_inclusive_floor_cents(HERO_LANDED_CENTS)


def test_hero_stamped_price_passes_with_net_and_margin(capsys: pytest.CaptureFixture[str]):
    assert main(["--landed", HERO_LANDED, "--price", "134.99", "--sku", "ISV-PD-PANEL"]) == 0
    out = capsys.readouterr().out
    assert "sku: ISV-PD-PANEL" in out
    assert "stripe_fee: $4.21" in out
    assert "net_profit: $40.79" in out
    assert "net_margin: 30.22%" in out
    assert "PASS" in out
    assert stripe_fee_cents(13499) == 421
    result = evaluate_quote(landed=HERO_LANDED, price="134.99", sku="ISV-PD-PANEL")
    assert result.passed is True
    assert result.net_profit_cents == 4079
    assert result.net_margin is not None
    assert f"{result.net_margin:.2%}" == "30.22%"


def test_hero_price_below_fee_inclusive_floor_fails(capsys: pytest.CaptureFixture[str]):
    assert main(["--landed", HERO_LANDED, "--price", "134.56"]) == 1
    out = capsys.readouterr().out
    assert "FAIL" in out
    result = evaluate_quote(landed=HERO_LANDED, price="134.56")
    assert result.passed is False
    assert result.price_cents == 13456
    assert result.fee_inclusive_floor_cents == 13457


def test_landed_cents_matches_dollar_parse():
    by_dollars = evaluate_quote(landed="89.99")
    by_cents = evaluate_quote(landed_cents=8999)
    assert by_dollars.total_landed_cents == by_cents.total_landed_cents == 8999
    assert by_dollars.plain_floor_cents == by_cents.plain_floor_cents
    assert by_dollars.fee_inclusive_floor_cents == by_cents.fee_inclusive_floor_cents


def test_addon_cost_rollups():
    result = evaluate_quote(
        landed="89.99",
        inbound="1.00",
        packaging="0.50",
        outbound="2.00",
        labor="3.00",
        reserve="1.00",
        tax="0.25",
    )
    # 89.99 + 1.00 + 0.50 + 2.00 + 3.00 + 1.00 + 0.25 = 97.74
    assert result.base_landed_cents == 8999
    assert result.inbound_cents == 100
    assert result.packaging_cents == 50
    assert result.outbound_cents == 200
    assert result.labor_cents == 300
    assert result.reserve_cents == 100
    assert result.tax_cents == 25
    assert result.total_landed_cents == 9774
    assert result.plain_floor_cents == plain_floor_cents(9774)
    assert result.fee_inclusive_floor_cents == fee_inclusive_floor_cents(9774)


def test_json_output(capsys: pytest.CaptureFixture[str]):
    assert main(["--landed", "89.99", "--price", "134.99", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["total_landed_cents"] == 8999
    assert payload["plain_floor"] == "128.56"
    assert payload["fee_inclusive_floor"] == "134.57"
    assert payload["price"] == "134.99"
    assert payload["net_profit"] == "40.79"
    assert payload["net_margin_pct"] == "30.22%"
    assert payload["pass"] is True
    assert payload["result"] == "PASS"
    assert "2.9% + $0.30" in payload["stripe_fee_note"]


def test_json_fail_exit_code(capsys: pytest.CaptureFixture[str]):
    assert main(["--landed-cents", "8999", "--price", "134.56", "--json"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["pass"] is False
    assert payload["result"] == "FAIL"


def test_decimal_precision_rejects_float_and_subcent():
    assert parse_dollars("89.99", "landed") == 8999
    assert parse_dollars(Decimal("89.99"), "landed") == 8999
    # Classic binary-float trap: 0.10 + 0.20 must stay exact cents.
    assert parse_dollars("0.10", "inbound") + parse_dollars("0.20", "tax") == 30
    with pytest.raises(TypeError):
        parse_dollars(89.99, "landed")
    with pytest.raises(ValueError):
        parse_dollars("89.999", "landed")
    with pytest.raises(TypeError):
        evaluate_quote(landed=89.99)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        evaluate_quote(landed="89.999")


def test_cli_subcommand_hero_pass_and_fail():
    assert cli_main(["quote-check", "--landed", "89.99", "--price", "134.99"]) == 0
    assert cli_main(["quote-check", "--landed", "89.99", "--price", "134.56"]) == 1
    assert cli_main(["quote-check", "--landed-cents", "8999"]) == 0


def test_cli_rejects_missing_or_duplicate_landed():
    with pytest.raises(SystemExit) as missing:
        main([])
    assert missing.value.code == 2
    with pytest.raises(SystemExit) as both:
        main(["--landed", "89.99", "--landed-cents", "8999"])
    assert both.value.code == 2


def test_cli_rejects_bad_landed(capsys: pytest.CaptureFixture[str]):
    assert main(["--landed", "89.999"]) == 2
    err = capsys.readouterr().err
    assert "error:" in err


def test_supplier_quote_sheet_covers_all_not_quoted_tbd_items():
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    sheet = QUOTE_SHEET.read_text(encoding="utf-8")
    missing = [item for item in catalog["meta"]["not_quoted_tbd"] if item not in sheet]
    assert missing == []
    assert "$89.99" in sheet
    assert "$179.99" in sheet
    assert "PD 60W" in sheet
    assert "PD3.0 max 45W" in sheet
    assert "python -m isurvive quote-check" in sheet
    assert "2.9% + $0.30" in sheet
    lowered = sheet.lower()
    assert "https://buy.stripe.com" not in lowered
    assert "https://checkout.stripe.com" not in lowered
