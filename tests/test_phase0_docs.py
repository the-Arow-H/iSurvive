from isurvive.catalog import ROOT


def _read(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")


def test_threat_model_labels_and_required_risks():
    text = _read("THREAT_MODEL.md")
    assert "design intent" in text
    assert "implemented" in text
    lowered = text.lower()
    assert "offline tamper" in lowered
    assert "replay" in lowered
    assert "flood" in lowered
    assert "duress" in lowered
    assert "device capture" in lowered
    assert "gpl" in lowered
    assert "reticulum" in lowered
    assert "ai-training" in lowered or "ai/ml training" in lowered
    assert "hash-checked" in lowered
    assert "cryptographically signed" not in lowered


def test_security_uses_github_private_advisory():
    text = _read("SECURITY.md")
    assert "https://github.com/the-Arow-H/iSurvive/security/advisories/new" in text
    assert "design intent" in text
    assert "implemented" in text
    assert "hash-checked" in text.lower()


def test_roadmap_is_honest_about_phase0():
    text = _read("ROADMAP.md")
    assert "Apache-2.0" in text
    assert "SIMULATED" in text
    assert "hash-checked" in text.lower()
    assert "Not built" in text or "not built" in text.lower()


def test_bom_marks_estimates_do_not_buy():
    text = _read("BOM.md")
    assert "ESTIMATE — DO NOT BUY UNTIL SIR LOCKS SPEND" in text
    assert "T-Watch" in text
