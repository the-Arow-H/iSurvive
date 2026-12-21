"""Clean-room checks (C1-C8 style) for GROKBOT_STARTER.md. Stdlib only."""
import re
import unittest
from pathlib import Path

STARTER = Path(__file__).resolve().parent.parent / "GROKBOT_STARTER.md"
ALLOWED_URL = "github.com/the-Arow-H/iSurvive"
ALLOWED_HOSTS = {"github.com", "www.epa.gov", "epa.gov", "www.ncei.noaa.gov", "www.ngdc.noaa.gov", "www.weather.gov"}

PERSONAL = ["sir", "arow", "artagnan", "hieronymus", "asheville", "jonesborough", "riker", "tiffany", "penelope", "desmond"]
BOTS = ["prime", "lanekeep", "jarvis", "fieldguide", "horus", "nyx", "forge", "kite", "sieve", "overwatch",
        "rook", "crosscheck", "liftoff", "origin"]
HOUSE = ["picks", "rota", "closeout", "rfq", "wholesale", "landed", "stripe", "brain-brick", "comfy", "upg"]
LEGACY = ["field kit operator", "spend log", "spend row", "one owner per task", "price floor", "landed / 0.70",
          "sir lock", "{{rota}}", "{{spend}}", "{{kit}}", "{{public_git}}", "{{origin}}", "eight lines", "brain-brick"]
SECRET_PATTERNS = [r"\b(sk|rk|pk)_(live|test)_", r"\bcs_(live|test)_", r"\bwhsec_", r"\bghp_[A-Za-z0-9]", r"\bAKIA[0-9A-Z]{8}",
                   r"-----BEGIN [A-Z ]*PRIVATE KEY", r"xox[bp]-", r"api[_-]?key\s*[:=]"]


def read():
    return STARTER.read_text(encoding="utf-8")


def scrub(text):
    """Remove the one allowed public repo URL (it contains the owner handle)."""
    return text.replace("https://" + ALLOWED_URL, "").replace(ALLOWED_URL, "")


def block_after(text, heading):
    m = re.search(r"^## " + re.escape(heading) + r".*?\n+```text\n(.*?)```", text, re.S | re.M)
    return m.group(1) if m else ""


class CleanRoomTests(unittest.TestCase):
    def test_c0_exists_nonempty(self):
        self.assertTrue(STARTER.is_file())
        self.assertGreater(len(read().strip()), 500)

    def test_c4_license_and_guardrail(self):
        t = read()
        self.assertIn("Apache-2.0", t)
        self.assertIn("NOT MEDICAL ADVICE", t)
        self.assertIn("HUMAN PUBLISH ONLY", t)
        self.assertIn("DO NOT AUTO-EXPORT", t)
        self.assertIn(ALLOWED_URL, t)

    def test_metadata_and_description_limit(self):
        t = read()
        for h in ("## Name", "## Title", "## Description", "## System instructions"):
            self.assertIn(h, t)
        desc = block_after(t, "Description").strip()
        self.assertTrue(desc)
        self.assertLessEqual(len(desc), 500)
        self.assertIn("NOT MEDICAL ADVICE", desc)
        self.assertIn("Apache-2.0", desc)

    def test_system_instructions_guardrails(self):
        sysi = block_after(read(), "System instructions").lower()
        self.assertTrue(sysi)
        for needle in ("not medical advice", "do not diagnose", "never state a dose", "wild plant",
                       "911", "wmm2025", "noaa weather radio", "zero telemetry", "epa"):
            self.assertIn(needle, sysi, needle)

    def test_c2_no_personal_bot_house_terms(self):
        t = scrub(read()).lower()
        for term in PERSONAL + BOTS + HOUSE:
            self.assertIsNone(re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", t), "leak: " + term)
        for bad in ("/workspace", "ops/", "house/", "prices.json", "k-01"):
            self.assertNotIn(bad, t, bad)

    def test_c1_no_secrets(self):
        t = read()
        for pat in SECRET_PATTERNS:
            self.assertIsNone(re.search(pat, t, re.I), pat)

    def test_no_legacy_spend_log_boilerplate(self):
        t = read().lower()
        for phrase in LEGACY:
            self.assertNotIn(phrase, t, phrase)

    def test_c5_only_allowlisted_urls(self):
        for host in re.findall(r"https?://([^/\s)>]+)", read()):
            self.assertIn(host.lower(), ALLOWED_HOSTS, host)
        self.assertNotIn("the-arow-h", scrub(read()).lower())


if __name__ == "__main__":
    unittest.main()
