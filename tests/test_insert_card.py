"""Printable Hero box-insert card draft."""

from __future__ import annotations

import re
from pathlib import Path

from isurvive.catalog import ROOT

CARD = ROOT / "docs" / "kit" / "INSERT-CARD.html"
EXT_ASSET = re.compile(
    r"""<(script|link|img|iframe|source|video|audio)\b[^>]*(?:src|href)\s*=\s*["']\s*(?:https?:)?//""",
    re.I,
)
ASSET_TAG = re.compile(r"<(script|link|img|iframe|source|video|audio)\b", re.I)
HTTP_URL = re.compile(r"https?://[^\s\"'<>]+", re.I)
LIVE_STRIPE = re.compile(r"https://(?:buy|checkout)\.stripe\.com/\S+", re.I)
KEY_PREFIX = re.compile(r"(?:sk_|rk_|whsec_|pk_live_)")
ALLOWED_URLS = {"https://github.com/the-Arow-H/iSurvive"}


def test_insert_card_draft_is_offline_and_honest():
    assert CARD.is_file()
    text = CARD.read_text(encoding="utf-8")

    assert "NOT MEDICAL ADVICE" in text
    assert "DRAFT" in text
    assert "DRAFT — DO NOT PRINT UNTIL K-07/K-08 CONFIRM SPECS & SUPPORT DETAILS" in text
    assert "ISV-PD-PANEL" in text
    assert "Apache-2.0" in text
    assert "LICENSE" in text
    assert "NOTICE" in text
    assert "PD output rating: TBD — confirm vendor spec before printing" in text
    assert "30-day returns on unused items in original packaging; see Customer policies." in text
    assert "[TBD: iSurvive support email]" in text
    assert "Support / returns / warranty: TBD — set before live ship" not in text
    assert "911" in text
    assert "1-800-222-1222" in text
    assert "never eat a wild plant on a single ID" in text
    assert "https://github.com/the-Arow-H/iSurvive" in text
    assert "python -m isurvive export-offline --out isurvive-offline.html --write-sha256" in text
    assert "sha256sum -c isurvive-offline.html.sha256" in text
    assert "@media print" in text
    assert "4in 6in" in text.replace(" ", "") or "4in 6in" in text

    assert ASSET_TAG.search(text) is None
    assert EXT_ASSET.search(text) is None
    assert "@import" not in text
    assert "cdn." not in text.lower()
    urls = set(HTTP_URL.findall(text))
    assert urls <= ALLOWED_URLS
    assert LIVE_STRIPE.search(text) is None
    assert "buy.stripe.com" not in text
    assert "checkout.stripe.com" not in text
    assert KEY_PREFIX.search(text) is None
    assert "60W" not in text
    assert "45W" not in text
    assert "$" not in text
