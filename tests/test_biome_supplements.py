"""Offline checks for the 12 draft biome supplements and the WMM2025 helper scripts.

Stdlib only; runs under pytest or `python3 -m unittest tests.test_biome_supplements`.
"""
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BIOMES = ROOT / "docs" / "biomes"
WMM = ROOT / "tools" / "wmm"

BIOME_FILES = [
    "BIOME-APPALACHIAN-DRAFT-2026-12-21.md",
    "BIOME-HOT-DESERT-SW-DRAFT-2026-12-21.md",
    "BIOME-PNW-RAINFOREST-DRAFT-2026-12-21.md",
    "BIOME-ALPINE-ROCKIES-SIERRA-DRAFT-2026-12-21.md",
    "BIOME-GREAT-PLAINS-DRAFT-2026-12-21.md",
    "BIOME-BOREAL-TAIGA-DRAFT-2026-12-21.md",
    "BIOME-ARCTIC-TUNDRA-DRAFT-2026-12-21.md",
    "BIOME-MEDITERRANEAN-CHAPARRAL-DRAFT-2026-12-21.md",
    "BIOME-SUBTROPICAL-WETLAND-GULF-DRAFT-2026-12-21.md",
    "BIOME-COLD-DESERT-GREAT-BASIN-DRAFT-2026-12-21.md",
    "BIOME-TROPICAL-RAINFOREST-DRAFT-2026-12-21.md",
    "BIOME-TROPICAL-SAVANNA-MONSOON-DRAFT-2026-12-21.md",
]

# Treatment / foraging vocabulary. Whole-word matches only, so benign words such
# as "disinfection" or "medical equipment" generators never trip it.
FORBIDDEN = re.compile(
    r"\b(first[- ]?aid|tourniquets?|hypothermi\w*|heat[- ]?stroke|dehydrat\w*|"
    r"snake[- ]?bites?|venom\w*|edible|forag\w*|cpr|wounds?|"
    r"medications?|dosage|antibiotics?|splints?)\b",
    re.IGNORECASE,
)
# A body line may still *name* a forbidden topic to say it is out of scope.
NEGATION = re.compile(r"\b(no|not|none|without|never|nor|non-clinical|non-medical)\b", re.IGNORECASE)


def banner_end(lines):
    """Index just past the leading blockquote (scope banner) within the top 15 lines."""
    i = 0
    while i < min(15, len(lines)) and not lines[i].startswith(">"):
        i += 1
    while i < len(lines) and lines[i].startswith(">"):
        i += 1
    return i


class BiomeSupplementTests(unittest.TestCase):
    def test_all_twelve_biomes_exist_with_banner(self):
        self.assertEqual(len(BIOME_FILES), 12)
        for name in BIOME_FILES:
            path = BIOMES / name
            self.assertTrue(path.is_file(), name)
            top = "\n".join(path.read_text(encoding="utf-8").splitlines()[:15])
            self.assertIn("NOT MEDICAL ADVICE", top, name)

    def test_no_clinical_or_foraging_terms_outside_banner(self):
        offenders = []
        for name in BIOME_FILES:
            lines = (BIOMES / name).read_text(encoding="utf-8").splitlines()
            start = banner_end(lines)
            self.assertGreater(start, 0, name)
            for n, line in enumerate(lines[start:], start + 1):
                if FORBIDDEN.search(line) and not NEGATION.search(line):
                    offenders.append(f"{name}:{n}: {line.strip()[:100]}")
        self.assertEqual(offenders, [])

    def test_forbidden_pattern_word_boundaries(self):
        self.assertIsNone(FORBIDDEN.search("chlorine disinfection of stored water"))
        self.assertIsNone(FORBIDDEN.search("ranger exception for medical equipment"))
        self.assertIsNotNone(FORBIDDEN.search("apply a tourniquet"))
        self.assertIsNotNone(FORBIDDEN.search("Foraging for edible plants"))

    def test_plan_and_decision_sheet_exist_and_non_empty(self):
        for name in ("GLOBAL-BIOME-PLAN-2026-12-21.md", "BIOME-SIR-DECISION-SHEET-2026-12-21.md"):
            path = BIOMES / name
            self.assertTrue(path.is_file(), name)
            self.assertGreater(path.stat().st_size, 0, name)

    def test_readme_index_exists(self):
        text = (BIOMES / "README.md").read_text(encoding="utf-8")
        self.assertIn("NOT MEDICAL ADVICE", text)
        for name in BIOME_FILES:
            self.assertIn(name, text)


class Wmm2025Tests(unittest.TestCase):
    def test_coefficient_files_present(self):
        cof = list((WMM / "data").rglob("WMM.COF"))
        self.assertTrue(cof, "WMM.COF missing under tools/wmm/data/")
        self.assertIn("WMM-2025", cof[0].read_text(encoding="utf-8").splitlines()[0])
        self.assertTrue(list((WMM / "data").rglob("WMM2025_TEST_VALUES.txt")))

    def test_all_check_scripts_present(self):
        self.assertEqual(len(list(WMM.glob("wmm_*_check.py"))), 12)

    def test_check_script_reproduces_noaa_test_values(self):
        script = WMM / "wmm_declination_check.py"
        proc = subprocess.run(
            [sys.executable, str(script)], capture_output=True, text=True, timeout=120, cwd=str(ROOT)
        )
        self.assertEqual(proc.returncode, 0, proc.stderr[-500:])
        num = r"(-?\d+\.?\d*)"
        pat = re.compile(
            rf"^test .* exp D {num} I {num} X {num} Y {num} Z {num} \| got D {num} I {num} X {num} Y {num} Z {num}$"
        )
        rows = [m.groups() for m in map(pat.match, proc.stdout.splitlines()) if m]
        self.assertGreaterEqual(len(rows), 12)
        for g in rows:
            exp, got = [float(x) for x in g[:5]], [float(x) for x in g[5:]]
            for e, o, tol in zip(exp, got, (0.01, 0.01, 0.2, 0.2, 0.2)):
                self.assertAlmostEqual(e, o, delta=tol)


if __name__ == "__main__":
    unittest.main()
