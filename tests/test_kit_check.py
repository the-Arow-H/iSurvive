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
        "--policies-html",
        str(docs / "customer-policies.html"),
    ]


def _fill_stripe_site_policies(docs: Path) -> None:
    path = docs / "customer-policies.html"
    text = path.read_text(encoding="utf-8")
    text = text.replace("DRAFT", "READY")
    text = text.replace("[TBD:", "[READY:")
    path.write_text(text, encoding="utf-8")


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


def test_default_check_scans_policy_page(capsys: pytest.CaptureFixture[str]):
    assert main([]) == 0
    out = capsys.readouterr().out
    assert "PASS  secret hygiene" in out
    assert "PASS  NOT MEDICAL ADVICE" in out
    assert "PASS  external resources" in out
    assert "PASS  local links" in out
    policies = (DOCS / "customer-policies.html").read_text(encoding="utf-8")
    assert "DRAFT" not in policies
    assert "[TBD: iSurvive support email]" in policies
    assert policies.count("[TBD:") == 1
    assert "NOT MEDICAL ADVICE" in policies
    for section_id in (
        "contact",
        "returns",
        "refunds",
        "disputes",
        "cancellations",
        "shipping",
    ):
        assert f'id="{section_id}"' in policies


def test_policy_page_missing_disclaimer_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    docs = _copy_docs(tmp_path)
    policies = docs / "customer-policies.html"
    policies.write_text(
        policies.read_text(encoding="utf-8").replace(
            "NOT MEDICAL ADVICE", "DISCLAIMER REMOVED"
        ),
        encoding="utf-8",
    )
    assert main(_paths(docs)) == 1
    out = capsys.readouterr().out
    assert "FAIL  NOT MEDICAL ADVICE" in out
    assert "customer-policies.html" in out


def test_policy_page_secret_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    docs = _copy_docs(tmp_path)
    policies = docs / "customer-policies.html"
    policies.write_text(
        policies.read_text(encoding="utf-8") + "\n<!-- sk_test_policyprobe -->\n",
        encoding="utf-8",
    )
    assert main(_paths(docs)) == 1
    out = capsys.readouterr().out
    assert "FAIL  secret hygiene" in out
    assert "customer-policies.html" in out


def test_policy_page_stripe_url_fails(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    docs = _copy_docs(tmp_path)
    policies = docs / "customer-policies.html"
    policies.write_text(
        policies.read_text(encoding="utf-8")
        + f'\n<a href="{TEST_PAYMENT_URL}">pay</a>\n',
        encoding="utf-8",
    )
    assert main(_paths(docs)) == 1
    out = capsys.readouterr().out
    assert "FAIL  Stripe URL hygiene" in out


def test_policy_page_external_resource_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    docs = _copy_docs(tmp_path)
    policies = docs / "customer-policies.html"
    policies.write_text(
        policies.read_text(encoding="utf-8").replace(
            "</body>",
            '<script src="https://cdn.example.invalid/policies.js"></script>\n</body>',
        ),
        encoding="utf-8",
    )
    assert main(_paths(docs)) == 1
    out = capsys.readouterr().out
    assert "FAIL  external resources" in out


def test_policy_page_broken_internal_link_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    docs = _copy_docs(tmp_path)
    policies = docs / "customer-policies.html"
    policies.write_text(
        policies.read_text(encoding="utf-8").replace(
            'href="index.html"',
            'href="missing-page.html"',
        ),
        encoding="utf-8",
    )
    assert main(_paths(docs)) == 1
    out = capsys.readouterr().out
    assert "FAIL  local links" in out


def test_require_stripe_site_fails_only_on_contact_placeholder(
    capsys: pytest.CaptureFixture[str],
):
    assert main(["--require-stripe-site"]) == 1
    out = capsys.readouterr().out
    assert "FAIL  stripe site policies" in out
    assert "[TBD: iSurvive support email]" in out
    assert "only remaining blocker" in out
    assert "DRAFT marker" not in out
    assert out.count("FAIL  ") == 1
    assert cli_main(["kit-check", "--require-stripe-site"]) == 1


def test_require_stripe_site_passes_when_filled(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    docs = _copy_docs(tmp_path)
    _fill_stripe_site_policies(docs)
    assert main(_paths(docs) + ["--require-stripe-site"]) == 0
    out = capsys.readouterr().out
    assert "PASS  stripe site policies" in out
    assert out.strip().endswith("PASS")


def test_require_stripe_site_passes_with_dummy_support_email(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    docs = _copy_docs(tmp_path)
    policies = docs / "customer-policies.html"
    policies.write_text(
        policies.read_text(encoding="utf-8").replace(
            "[TBD: iSurvive support email]",
            "support@example.com",
        ),
        encoding="utf-8",
    )
    assert main(_paths(docs) + ["--require-stripe-site"]) == 0
    out = capsys.readouterr().out
    assert "PASS  stripe site policies" in out
    assert out.strip().endswith("PASS")


def test_require_stripe_site_missing_section_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    docs = _copy_docs(tmp_path)
    _fill_stripe_site_policies(docs)
    policies = docs / "customer-policies.html"
    policies.write_text(
        policies.read_text(encoding="utf-8").replace('id="returns"', 'id="returns-removed"'),
        encoding="utf-8",
    )
    assert main(_paths(docs) + ["--require-stripe-site"]) == 1
    out = capsys.readouterr().out
    assert "FAIL  stripe site policies" in out
    assert "returns" in out


def test_require_stripe_site_missing_storefront_link_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    docs = _copy_docs(tmp_path)
    _fill_stripe_site_policies(docs)
    index_html = docs / "index.html"
    index_html.write_text(
        index_html.read_text(encoding="utf-8").replace(
            "customer-policies.html", "kit/kit.html"
        ),
        encoding="utf-8",
    )
    assert main(_paths(docs) + ["--require-stripe-site"]) == 1
    out = capsys.readouterr().out
    assert "FAIL  stripe site policies" in out
    assert "index.html does not link" in out


def test_require_stripe_site_missing_policy_page_fails(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    docs = _copy_docs(tmp_path)
    (docs / "customer-policies.html").unlink()
    assert main(_paths(docs) + ["--require-stripe-site"]) == 1
    out = capsys.readouterr().out
    assert "FAIL" in out
    assert "customer-policies.html" in out
