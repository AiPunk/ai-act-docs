"""Rule-based pre-classification of one AI system.

The result is a structured starting point for a legal assessment, not the
assessment itself. Every finding carries the article it is based on.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .catalog import load

LEVELS = ("prohibited", "high", "limited", "minimal")


@dataclass
class Result:
    level: str
    reasons: list[str] = field(default_factory=list)
    obligations: list[str] = field(default_factory=list)
    applies_from: str | None = None
    warnings: list[str] = field(default_factory=list)


class InputError(ValueError):
    pass


def classify(spec: dict) -> Result:
    cat = load()
    c = spec.get("classification") or {}
    role = (spec.get("system") or {}).get("role", "provider")
    if role not in ("provider", "deployer"):
        raise InputError(f"system.role must be 'provider' or 'deployer', got {role!r}")

    prohibited = _codes(c.get("prohibited_practices"), cat["prohibited"], "prohibited_practices")
    annex_iii = _codes(c.get("annex_iii"), cat["annex_iii"], "annex_iii")
    derogation = _codes(c.get("derogation"), cat["derogation"], "derogation")
    transparency = _codes(c.get("transparency"), cat["transparency"], "transparency")
    profiling = bool(c.get("profiling", False))
    annex_i = bool(c.get("annex_i_product", False))

    if prohibited:
        return Result(
            level="prohibited",
            reasons=[f"Art. 5(1)({k[1:]}): {cat['prohibited'][k]}" for k in prohibited],
            applies_from=cat["dates"]["prohibitions"],
            warnings=["The practice may not be placed on the market or used in the EU."],
        )

    reasons: list[str] = []
    warnings: list[str] = []
    high = False
    applies_from = None

    if annex_i:
        high = True
        applies_from = cat["dates"]["high_risk_annex_i"]
        reasons.append("Art. 6(1): safety component of a product covered by Annex I legislation")

    if annex_iii:
        reasons += [f"Annex III point {k}: {cat['annex_iii'][k]}" for k in annex_iii]
        if derogation and not profiling:
            reasons += [f"Art. 6(3)({k}): {cat['derogation'][k]}" for k in derogation]
            warnings.append(
                "Derogation claimed: document the assessment before placing on the market "
                "(Art. 6(4)) and check whether registration is still required."
            )
        else:
            if derogation and profiling:
                warnings.append("Art. 6(3) derogation does not apply: the system profiles natural persons.")
            high = True
            applies_from = applies_from or cat["dates"]["high_risk_annex_iii"]

    obligations: list[str] = []
    if high:
        obligations += cat["obligations"][f"high_risk_{role}"]
    if transparency:
        obligations += [cat["transparency"][k] for k in transparency]
        applies_from = applies_from or cat["dates"]["transparency_art50"]
    obligations += cat["obligations"]["all"]

    if high:
        level = "high"
    elif transparency:
        level = "limited"
        reasons.append("Art. 50: transparency obligations apply")
    else:
        level = "minimal"
        if not annex_iii:
            reasons.append("No prohibited practice, no Annex I or Annex III use case, no Art. 50 trigger")

    if c.get("gpai"):
        warnings.append("Built on a general-purpose AI model: request the provider's documentation (Art. 53).")

    return Result(level, reasons, obligations, applies_from, warnings)


def _codes(values, allowed: dict, field_name: str) -> list[str]:
    values = [str(v) for v in (values or [])]
    unknown = [v for v in values if v not in allowed]
    if unknown:
        raise InputError(f"unknown code(s) in classification.{field_name}: {', '.join(unknown)}")
    return values
