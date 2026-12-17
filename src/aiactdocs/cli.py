"""Command line interface: ``aiactdocs check|render|codes|init``."""

from __future__ import annotations

import argparse
import glob
import sys
from importlib.resources import files
from pathlib import Path

import yaml

from .catalog import load
from .classify import InputError, classify
from .render import completeness, render_all


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="aiactdocs", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="pre-classify one or more systems")
    c.add_argument("specs", nargs="+", type=Path)

    r = sub.add_parser("render", help="write technical documentation and model card")
    r.add_argument("spec", type=Path)
    r.add_argument("-o", "--out", type=Path, default=Path("docs-out"))

    sub.add_parser("codes", help="list all codes usable in the YAML file")

    i = sub.add_parser("init", help="write an empty template")
    i.add_argument("path", type=Path, nargs="?", default=Path("system.yaml"))

    a = p.parse_args(argv)
    try:
        if a.cmd == "check":
            for path in _expand(a.specs):
                _check(path)
        elif a.cmd == "render":
            for path in render_all(_read(a.spec), a.out):
                print(f"wrote {path}")
        elif a.cmd == "codes":
            _codes()
        elif a.cmd == "init":
            if a.path.exists():
                print(f"{a.path} exists, not overwritten", file=sys.stderr)
                return 1
            a.path.write_text(files("aiactdocs").joinpath("template.yaml").read_text("utf-8"), "utf-8")
            print(f"wrote {a.path}")
    except (InputError, FileNotFoundError, yaml.YAMLError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


def _expand(paths: list[Path]) -> list[Path]:
    """Expand wildcards ourselves, because Windows shells do not."""
    out: list[Path] = []
    for p in paths:
        matches = [Path(m) for m in sorted(glob.glob(str(p)))] if any(ch in str(p) for ch in "*?[") else []
        out += matches or [p]
    return out


def _read(path: Path) -> dict:
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def _check(path: Path) -> None:
    spec = _read(path)
    res = classify(spec)
    filled, total = completeness(spec)
    name = (spec.get("system") or {}).get("name", path.stem)
    print(f"{name}: {res.level.upper()}" + (f" (from {res.applies_from})" if res.applies_from else ""))
    for line in res.reasons:
        print(f"  - {line}")
    for line in res.warnings:
        print(f"  ! {line}")
    role = (spec.get("system") or {}).get("role", "provider")
    if res.level == "high" and role == "provider":
        print(f"  Annex IV documentation: {filled}/{total} sections filled")
    print()


def _codes() -> None:
    cat = load()
    for group in ("prohibited", "annex_iii", "derogation", "transparency"):
        print(f"{group}:")
        for k, v in cat[group].items():
            print(f"  {k:<36} {v}")
        print()


if __name__ == "__main__":
    raise SystemExit(main())
