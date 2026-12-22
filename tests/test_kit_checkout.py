"""Stdlib tests for the static kit checkout page (docs/kit/). Run from repo root:
python3 -m unittest discover -s tests -p "test_kit_checkout.py"
"""
import json
import math
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "docs" / "kit"
CATALOG = KIT / "catalog.json"
HTML = KIT / "kit.html"
WIRING = ROOT / "docs" / "KIT-CHECKOUT-WIRING.md"
DISCLOSURE = "illustrative retail snapshot (2026-12-21), pending wholesale quotes"
DISABLED_LABEL = "Checkout opening soon — test-mode wiring ready"
HERO = "ISV-PD-PANEL"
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


def plain_floor(landed):
    return (landed * 100 + 69) // 70


def fee(price):
    return (price * 29 + 500) // 1000 + 30  # half-up(2.9%) + 30 cents


def fee_inclusive_floor(landed):
    p = -(-((landed + 30) * 1000) // 671)  # ceil((landed+30)/0.671)
    while (p - landed - fee(p)) * 100 < 30 * p:
        p += 1
    return p


LIVE_STRIPE_URL = re.compile(
    r"https://(?:buy|checkout)\.stripe\.com/\S+",
    re.I,
)


def _stripe_blob_forbidden(text):
    return (
        "cs_live_" in text
        or LIVE_STRIPE_URL.search(text)
        or re.search(r"(sk|pk|rk)_(live|test)_", text)
    )


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = json.loads(CATALOG.read_text(encoding="utf-8"))
        cls.items = cls.cat["items"]
        cls.by = {i["sku"]: i for i in cls.items}

    def test_non_empty_and_meta(self):
        self.assertTrue(self.items)
        self.assertEqual(self.cat["meta"]["source_date"], "2026-12-21")
        self.assertEqual(len({i["sku"] for i in self.items}), len(self.items))
        self.assertEqual(self.cat["meta"]["hero_sku"], HERO)
        self.assertEqual(self.cat["meta"]["launch_scope"], "hero_only")
        self.assertEqual(self.cat["meta"]["price_disclosure"], DISCLOSURE)
        self.assertIsNone(self.cat["meta"]["stripe_payment_link_url"])
        self.assertEqual(self.cat["meta"]["checkout_disabled_label"], DISABLED_LABEL)

    def test_plain_formula_is_ceil(self):
        from fractions import Fraction
        for i in range(1, 200000, 7):
            self.assertEqual(plain_floor(i), math.ceil(Fraction(i) / Fraction(7, 10)))
        self.assertEqual(plain_floor(8999), 12856)
        self.assertEqual(plain_floor(114544), 163635)

    def test_floors_and_prices(self):
        priced = 0
        for it in self.items:
            self.assertEqual(it["price_disclosure"], DISCLOSURE, it["sku"])
            self.assertIsNone(it["stripe_payment_link_url"], it["sku"])
            if it["landed_cost_cents"] is None:
                for k in ("plain_floor_cents", "fee_inclusive_floor_cents", "proposed_retail_cents"):
                    self.assertIsNone(it[k], it["sku"])
                continue
            priced += 1
            for L, P, F in [(it["landed_cost_cents"], it["plain_floor_cents"], it["fee_inclusive_floor_cents"])] + [
                (v["landed_cost_cents"], v["plain_floor_cents"], v["fee_inclusive_floor_cents"]) for v in it.get("variants", [])
            ]:
                self.assertEqual(P, plain_floor(L), it["sku"])
                self.assertEqual(F, fee_inclusive_floor(L), it["sku"])
            self.assertGreaterEqual(it["proposed_retail_cents"], it["fee_inclusive_floor_cents"], it["sku"])
            self.assertGreaterEqual(it["proposed_retail_cents"], it["plain_floor_cents"], it["sku"])
            net = it["proposed_retail_cents"] - it["landed_cost_cents"] - fee(it["proposed_retail_cents"])
            self.assertEqual(net, it["net_after_fee_at_proposal_cents"], it["sku"])
            self.assertGreaterEqual(net * 100, 30 * it["proposed_retail_cents"], it["sku"])
        self.assertEqual(priced, 9)

    def test_hero_numbers_and_launch_scope(self):
        h = self.by[HERO]
        self.assertEqual(
            (h["landed_cost_cents"], h["plain_floor_cents"], h["fee_inclusive_floor_cents"], h["proposed_retail_cents"]),
            (8999, 12856, 13457, 13499),
        )
        self.assertEqual(h["list_price_cents"], 13499)
        self.assertEqual(h["net_after_fee_at_proposal_cents"], 4079)
        self.assertEqual(h["launch_status"], "LAUNCH")
        self.assertTrue(h["launch_scope"])
        for sku in PARK_SKUS:
            self.assertEqual(self.by[sku]["launch_status"], "PARK", sku)
            self.assertFalse(self.by[sku]["launch_scope"], sku)
        launch = [i["sku"] for i in self.items if i.get("launch_status") == "LAUNCH"]
        self.assertEqual(launch, [HERO])

    def test_bundle_landed_is_sum_of_components(self):
        idx = {"ISV-KIT-ENTRY": "budget", "ISV-KIT-CORE": "sweet_spot", "ISV-KIT-PRO": "rugged_pro"}
        for b, tier in idx.items():
            total = sum(
                next(v for v in self.by[c]["variants"] if v["tier"] == tier)["landed_cost_cents"]
                for c in self.by[b]["components"]
            )
            self.assertEqual(total, self.by[b]["landed_cost_cents"], b)
        self.assertEqual(self.by["ISV-KIT-PRO"]["plain_floor_cents"], 163635)

    def test_no_live_stripe(self):
        for p in (CATALOG, HTML, WIRING):
            t = p.read_text(encoding="utf-8")
            self.assertFalse(_stripe_blob_forbidden(t), p)
            self.assertNotIn("cs_live_", t)
            self.assertNotRegex(t, r"(sk|pk|rk)_(live|test)_")

    def test_hero_vendor_caveat_in_catalog(self):
        blob = CATALOG.read_text(encoding="utf-8")
        self.assertIn("$89.99", blob)
        self.assertIn("$179.99", blob)
        self.assertIn("PD 60W", blob)
        self.assertIn("PD3.0 max 45W", blob)
        self.assertIn(DISCLOSURE, blob)


class HtmlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = HTML.read_text(encoding="utf-8")

    def test_offline_safe(self):
        ext = re.compile(r"""(?:src|href)\s*=\s*["']\s*(?:https?:)?//""", re.I)
        for m in re.finditer(r"<(script|img|link|iframe|source|video|audio)\b[^>]*>", self.t, re.I):
            tag = m.group(0)
            if m.group(1).lower() == "link" and "stylesheet" not in tag.lower():
                continue
            self.assertIsNone(ext.search(tag), tag)
        self.assertNotRegex(self.t, r"@import|url\(\s*[\"']?https?:")

    def test_script_closed(self):
        self.assertEqual(self.t.count("<script"), self.t.count("</script>"))

    def test_markers(self):
        self.assertIn("NOT MEDICAL ADVICE", self.t)
        self.assertIn(DISCLOSURE, self.t)
        self.assertIn(DISABLED_LABEL, self.t)
        self.assertIn("https://github.com/the-Arow-H/iSurvive", self.t)
        self.assertIn("Self-source BOM", self.t)
        self.assertIn("$179.99", self.t)
        self.assertIn("PD 60W vs PD3.0 max 45W", self.t)
        for k in range(1, 9):
            self.assertIn("K-0%d" % k, self.t)

    def test_every_sku_referenced(self):
        cat = json.loads(CATALOG.read_text(encoding="utf-8"))
        for it in cat["items"]:
            self.assertIn(it["sku"], self.t)

    def test_hero_buy_disabled_without_payment_link(self):
        self.assertIn('id="hero-buy"', self.t)
        self.assertIn("disabled", self.t)
        self.assertIn(DISABLED_LABEL, self.t)
        self.assertIn('"stripe_payment_link_url": null', self.t)
        self.assertIsNone(LIVE_STRIPE_URL.search(self.t))

    def test_park_rows_marked(self):
        for sku in PARK_SKUS:
            self.assertRegex(self.t, rf"{sku}[\s\S]{{0,400}}PARK")


class WiringDocTests(unittest.TestCase):
    def test_five_step_checklist(self):
        text = WIRING.read_text(encoding="utf-8")
        self.assertTrue(WIRING.is_file())
        for n in range(1, 6):
            self.assertRegex(text, rf"(?m)^{n}\. ")
        self.assertIn("stripe_payment_link_url", text)
        self.assertIn("catalog.json", text)
        self.assertIn("$134.99", text)
        self.assertIn("$134.57", text)
        self.assertIsNone(LIVE_STRIPE_URL.search(text))


if __name__ == "__main__":
    unittest.main()
