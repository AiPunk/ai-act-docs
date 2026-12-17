"""Render technical documentation (Annex IV structure) and a model card."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

from jinja2 import Environment, PackageLoader, StrictUndefined

from .catalog import load
from .classify import Result, classify

# (Annex IV reference, heading, path in the YAML spec)
ANNEX_IV: list[tuple[str, str, str]] = [
    ("1(a)", "Intended purpose", "documentation.general.intended_purpose"),
    ("1(b)", "Interaction with other hardware, software and AI systems", "documentation.general.interactions"),
    ("1(c)", "Software versions and update requirements", "documentation.general.software_versions"),
    ("1(d)", "Forms in which the system is placed on the market", "documentation.general.distribution_form"),
    ("1(e)", "Hardware on which the system runs", "documentation.general.hardware"),
    ("1(g)", "User interface for the deployer", "documentation.general.user_interface"),
    ("1(h)", "Instructions for use", "documentation.general.instructions_for_use"),
    ("2(a)", "Development methods, pre-trained models and third-party tools", "documentation.development.methods"),
    ("2(b)", "Design specifications, key choices and trade-offs", "documentation.development.design_choices"),
    ("2(c)", "System architecture and computational resources", "documentation.development.architecture"),
    ("2(d)", "Data requirements, provenance, labelling and cleaning", "documentation.development.data"),
    ("2(e)", "Assessment of human oversight measures (Art. 14)", "documentation.development.human_oversight"),
    ("2(f)", "Pre-determined changes", "documentation.development.predetermined_changes"),
    ("2(g)", "Validation and testing: data, metrics, logs", "documentation.development.validation_and_testing"),
    ("2(h)", "Cybersecurity measures", "documentation.development.cybersecurity"),
    ("3", "Capabilities and limitations, incl. accuracy for groups of persons", "documentation.monitoring.capabilities_and_limitations"),
    ("3", "Foreseeable unintended outcomes and risks", "documentation.monitoring.foreseeable_risks"),
    ("3", "Specifications for input data", "documentation.monitoring.input_data"),
    ("4", "Appropriateness of the performance metrics", "documentation.metrics_rationale"),
    ("5", "Risk management system (Art. 9)", "documentation.risk_management"),
    ("6", "Relevant changes over the lifecycle", "documentation.lifecycle_changes"),
    ("7", "Harmonised standards or other solutions applied", "documentation.standards"),
    ("8", "EU declaration of conformity (Art. 47)", "documentation.declaration_of_conformity"),
    ("9", "Post-market monitoring plan (Art. 72)", "documentation.post_market_monitoring"),
]

MODEL_CARD = [
    ("Model type", "model.type"),
    ("Training data", "model.training_data"),
    ("Evaluation data", "model.evaluation_data"),
    ("Limitations", "model.limitations"),
    ("Fairness and bias checks", "model.fairness"),
    ("Owner / contact", "model.owner"),
]


@dataclass
class Section:
    ref: str
    title: str
    text: str | None


def get(spec: dict, path: str):
    node = spec
    for part in path.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    if isinstance(node, str):
        node = node.strip()
    return node or None


def completeness(spec: dict) -> tuple[int, int]:
    filled = sum(1 for _, _, p in ANNEX_IV if get(spec, p))
    return filled, len(ANNEX_IV)


def _env() -> Environment:
    env = Environment(
        loader=PackageLoader("aiactdocs", "templates"),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
        keep_trailing_newline=True,
    )
    return env


def render_all(spec: dict, out_dir: Path, today: date | None = None) -> list[Path]:
    result: Result = classify(spec)
    filled, total = completeness(spec)
    ctx = dict(
        system=spec.get("system") or {},
        result=result,
        catalog_source=load()["source"],
        today=(today or date.today()).isoformat(),
        sections=[Section(r, t, get(spec, p)) for r, t, p in ANNEX_IV],
        card=[(label, get(spec, p)) for label, p in MODEL_CARD],
        metrics=get(spec, "model.metrics") or [],
        filled=filled,
        total=total,
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name in ("technical_documentation.md", "model_card.md"):
        path = out_dir / name
        path.write_text(_env().get_template(name + ".j2").render(**ctx), encoding="utf-8")
        written.append(path)
    return written
