"""Launch-readiness kit-check CLI and Hero storefront preflight."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from isurvive.cli import main as cli_main
from isurvive.kit_check import main

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
TEST_PAYMENT_URL = "https://buy.stripe.com/test_isurvivePanelPreview"
LIVE_PAYMENT_URL = "https://buy.stripe.com/isurviveLivePanel"


def _copy_docs(tmp_path: Path) -> Path:
    dest = tmp_path / "docs"
    shutil.copytree(DOCS, dest)
    return dest


def _paths(docs: Path) -> list[str]:
    return [
        "--catalog",
        str(docs / "kit" / "catalog.json"),
        "--kit-html",
        str(docs / "kit" / "kit.html"),
        "--index-html",
        str(docs / "index.html"),
    ]


def _load_catalog(docs: Path) -> dict:
    return json.loads((docs / "kit" / "catalog.json").read_text(encoding="utf-8"))


def _write_catalog(docs: Path, catalog: dict) -> None:
    (docs / "kit" / "catalog.json").write_text(
        json.dumps(catalog, indent=2) + "\n",
        encoding="utf-8",
    )


def test_real_repo_files_pass(capsys: pytest.CaptureFixture[str]):
    assert main([]) == 0
    out = capsys.readouterr().out
    assert "PASS  K-01 launch scope" in out
    assert "PASS  K-03/K-04 math" in out
    assert "stripe_fee=$4.21" in out
    assert "net_margin=30.22%" in out
    assert "plain_floor=12856" in out
    assert "fee_inclusive_floor=13457" in out
    assert out.strip().endswith("PASS")
    assert cli_main(["kit-check"]) == 0


def test_json_hero_margin_fields(capsys: pytest.CaptureFixture[str]):
    assert main(["--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["pass"] is True
    assert payload["result"] == "PASS"
    assert payload["sku"] == "ISV-PD-PANEL"
    assert payload["landed_cost_cents"] == 8999
    assert payload["list_price_cents"] == 13499
    assert payload["plain_floor_cents"] == 12856
    assert payload["fee_inclusive_floor_cents"] == 13457
    assert payload["stripe_fee_cents"] == 421
    assert payload["stripe_fee"] == "4.21"
    assert payload["net_profit_cents"] == 4079
    assert payload["net_profit"] == "40.79"
    assert payload["net_margin_pct"] == "30.22%"
    assert all(item["pass"] is True for item in payload["checks"])


def test_live_stripe_url_fails_even_with_allow_test_url(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    docs = _copy_docs(tmp_path)
    catalog = _load_catalog(docs)
    catalog["meta"]["stripe_payment_link_url"] = LIVE_PAYMENT_URL
    _write_catalog(docs, catalog)
    assert main(_paths(docs) + ["--allow-test-url"]) == 1
    out = capsys.readouterr().out
    assert "FAIL" in out
    assert "live Stripe URL" in out or "Stripe URL hygiene" in out


def test_test_url_requires_allow_flag(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    docs = _copy_docs(tmp_path)
    catalog = _load_catalog(docs)
    catalog["meta"]["stripe_payment_link_url"] = TEST_PAYMENT_URL
    _write_catalog(docs, catalog)
    args = _paths(docs)
    assert main(args) == 1
    failed = capsys.readouterr().out
    assert "FAIL" in failed
    assert main(args + ["--allow-test-url"]) == 0
    passed = capsys.readouterr().out
    assert passed.strip().endswith("PASS")


@pytest.mark.parametrize("secret", ["sk_test_injected", "sk_live_injected"])
def test_injected_secret_prefix_fails(
    tmp_path: Path, secret: str, capsys: pytest.CaptureFixture[str]
):
    docs = _copy_docs(tmp_path)
    catalog = _load_catalog(docs)
    catalog["meta"]["injected_secret_probe"] = secret
    _write_catalog(docs, catalog)
    assert main(_paths(docs)) == 1
    out = capsys.readouterr().out
    assert "FAIL  secret hygiene" in out
    assert secret[:7] in out


def test_missing_disclaimer_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    docs = _copy_docs(tmp_path)
    kit_html = docs / "kit" / "kit.html"
    kit_html.write_text(
        kit_html.read_text(encoding="utf-8").replace("NOT MEDICAL ADVICE", "DISCLAIMER REMOVED"),
        encoding="utf-8",
    )
    assert main(_paths(docs)) == 1
    out = capsys.readouterr().out
    assert "FAIL  NOT MEDICAL ADVICE" in out


def test_external_script_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    docs = _copy_docs(tmp_path)
    kit_html = docs / "kit" / "kit.html"
    kit_html.write_text(
        kit_html.read_text(encoding="utf-8").replace(
            "</body>",
            '<script src="https://cdn.example.invalid/kit.js"></script>\n</body>',
        ),
        encoding="utf-8",
    )
    assert main(_paths(docs)) == 1
    out = capsys.readouterr().out
    assert "FAIL  external resources" in out


def test_second_launch_scope_sku_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    docs = _copy_docs(tmp_path)
    catalog = _load_catalog(docs)
    for item in catalog["items"]:
        if item["sku"] == "ISV-PD-BANK":
            item["launch_scope"] = True
            item["launch_status"] = "LAUNCH"
            break
    _write_catalog(docs, catalog)
    assert main(_paths(docs)) == 1
    out = capsys.readouterr().out
    assert "FAIL  K-01 launch scope" in out


def test_price_below_fee_inclusive_floor_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    docs = _copy_docs(tmp_path)
    catalog = _load_catalog(docs)
    for item in catalog["items"]:
        if item["sku"] == "ISV-PD-PANEL":
            item["list_price_cents"] = 13456
            break
    _write_catalog(docs, catalog)
    assert main(_paths(docs)) == 1
    out = capsys.readouterr().out
    assert "FAIL  K-03/K-04 math" in out
    assert "13456" in out
    assert "13457" in out
