from datetime import date
from pathlib import Path

import pytest
import yaml

from aiactdocs.classify import InputError, classify
from aiactdocs.cli import main
from aiactdocs.render import completeness, render_all

EXAMPLES = Path(__file__).parent.parent / "examples"


def load(name):
    return yaml.safe_load((EXAMPLES / name).read_text(encoding="utf-8"))


def test_life_insurance_pricing_is_high_risk_even_with_claimed_derogation():
    res = classify(load("life-underwriting-score.yaml"))
    assert res.level == "high"
    assert res.applies_from == "2027-12-02"
    assert any("profiles natural persons" in w for w in res.warnings)
    assert any(o.startswith("Art. 9") for o in res.obligations)


def test_deployer_gets_deployer_obligations_and_fria():
    res = classify(load("credit-scoring-deployer.yaml"))
    assert res.level == "high"
    assert any(o.startswith("Art. 27") for o in res.obligations)
    assert not any(o.startswith("Art. 17") for o in res.obligations)


def test_derogation_without_profiling_is_not_high_risk():
    res = classify(load("loan-document-completeness.yaml"))
    assert res.level == "minimal"
    assert any("Art. 6(4)" in w for w in res.warnings)


def test_chatbot_has_transparency_obligations():
    res = classify(load("customer-chatbot.yaml"))
    assert res.level == "limited"
    assert res.applies_from == "2026-08-02"
    assert any("Art. 53" in w for w in res.warnings)


def test_prohibited_practice_wins():
    res = classify({"classification": {"prohibited_practices": ["5c"], "annex_iii": ["5b"]}})
    assert res.level == "prohibited"


def test_unknown_code_is_rejected():
    with pytest.raises(InputError):
        classify({"classification": {"annex_iii": ["9z"]}})


def test_render_writes_documents(tmp_path):
    spec = load("life-underwriting-score.yaml")
    paths = render_all(spec, tmp_path, today=date(2026, 12, 16))
    doc = (tmp_path / "technical_documentation.md").read_text(encoding="utf-8")
    assert len(paths) == 2
    assert "**high**" in doc
    assert "TODO" in doc  # some Annex IV sections are intentionally left open
    filled, total = completeness(spec)
    assert f"{filled} of {total}" in doc


def test_cli_check_and_init(tmp_path, capsys):
    assert main(["check", str(EXAMPLES / "customer-chatbot.yaml")]) == 0
    assert "LIMITED" in capsys.readouterr().out
    target = tmp_path / "system.yaml"
    assert main(["init", str(target)]) == 0
    assert classify(yaml.safe_load(target.read_text())).level == "minimal"
