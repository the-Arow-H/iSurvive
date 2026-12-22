"""Stdlib tests for the static kit checkout draft (docs/kit/). Run from repo root:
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


def plain_floor(landed):
    return (landed * 100 + 69) // 70


def fee(price):
    return (price * 29 + 500) // 1000 + 30  # half-up(2.9%) + 30 cents


def fee_inclusive_floor(landed):
    p = -(-((landed + 30) * 1000) // 671)  # ceil((landed+30)/0.671)
    while (p - landed - fee(p)) * 100 < 30 * p:
        p += 1
    return p


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = json.loads(CATALOG.read_text(encoding="utf-8"))
        cls.items = cls.cat["items"]

    def test_non_empty_and_meta(self):
        self.assertTrue(self.items)
        self.assertEqual(self.cat["meta"]["source_date"], "2026-12-21")
        self.assertEqual(len({i["sku"] for i in self.items}), len(self.items))
        self.assertIn("ISV-PD-PANEL", {i["sku"] for i in self.items})

    def test_plain_formula_is_ceil(self):
        from fractions import Fraction
        for i in range(1, 200000, 7):
            self.assertEqual(plain_floor(i), math.ceil(Fraction(i) / Fraction(7, 10)))
        self.assertEqual(plain_floor(8999), 12856)

    def test_floors_and_prices(self):
        priced = 0
        for it in self.items:
            self.assertEqual(it["payment_link_status"], "PENDING_SIR_STAMP", it["sku"])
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

    def test_hero_numbers(self):
        h = next(i for i in self.items if i["sku"] == "ISV-PD-PANEL")
        self.assertEqual((h["landed_cost_cents"], h["plain_floor_cents"], h["fee_inclusive_floor_cents"], h["proposed_retail_cents"]),
                         (8999, 12856, 13457, 13499))

    def test_bundle_landed_is_sum_of_components(self):
        by = {i["sku"]: i for i in self.items}
        idx = {"ISV-KIT-ENTRY": "budget", "ISV-KIT-CORE": "sweet_spot", "ISV-KIT-PRO": "rugged_pro"}
        for b, tier in idx.items():
            total = sum(next(v for v in by[c]["variants"] if v["tier"] == tier)["landed_cost_cents"] for c in by[b]["components"])
            self.assertEqual(total, by[b]["landed_cost_cents"], b)

    def test_no_live_stripe(self):
        for p in (CATALOG, HTML):
            t = p.read_text(encoding="utf-8")
            self.assertNotIn("cs_live_", t)
            self.assertNotIn("buy.stripe.com", t)
            self.assertNotRegex(t, r"(sk|pk|rk)_(live|test)_")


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
        self.assertIn("PENDING_SIR_STAMP", self.t)
        self.assertIn("https://github.com/the-Arow-H/iSurvive", self.t)
        for k in range(1, 9):
            self.assertIn("K-0%d" % k, self.t)

    def test_every_sku_referenced(self):
        cat = json.loads(CATALOG.read_text(encoding="utf-8"))
        for it in cat["items"]:
            self.assertIn(it["sku"], self.t)

    def test_buttons_disabled(self):
        btns = re.findall(r"<button[^>]*data-payment-link[^>]*>", self.t)
        self.assertGreaterEqual(len(btns), 10)
        for b in btns:
            self.assertIn("disabled", b)
            self.assertIn('data-payment-link="STRIPE_PAYMENT_LINK_PENDING_SIR_STAMP"', b)


if __name__ == "__main__":
    unittest.main()
