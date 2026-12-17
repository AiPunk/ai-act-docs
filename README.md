# ai-act-docs

**From a short YAML description of an AI system to an EU AI Act
pre-classification, a list of obligations and a first draft of the Annex IV
technical documentation.**

Teams in banks and insurers usually start AI Act work with the same three
questions: *Is this system high-risk? What do we have to do, and by when? What
is still missing in our documentation?* This tool answers them in a
repeatable, reviewable way, so the answer lives in the repository next to the
model instead of in a slide deck.

```
$ aiactdocs check examples/*.yaml      # excerpt

Underwriting Risk Score: HIGH (from 2027-12-02)
  - Annex III point 5c: Essential services: risk assessment and pricing for natural persons in life and health insurance
  ! Art. 6(3) derogation does not apply: the system profiles natural persons.
  Annex IV documentation: 18/24 sections filled

Loan File Completeness Check: MINIMAL
  - Annex III point 5b: Essential services: creditworthiness or credit score of natural persons (not fraud detection)
  - Art. 6(3)(a): Performs a narrow procedural task
  - Art. 6(3)(d): Performs a preparatory task to an assessment relevant for the Annex III use case
  ! Derogation claimed: document the assessment before placing on the market (Art. 6(4)) and check whether registration is still required.

Service Assistant: LIMITED (from 2026-08-02)
  - Art. 50: transparency obligations apply
  ! Built on a general-purpose AI model: request the provider's documentation (Art. 53).
```

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e .

aiactdocs init my-system.yaml    # empty template with comments
aiactdocs codes                  # all codes for Art. 5, Annex III, Art. 6(3), Art. 50
aiactdocs check my-system.yaml
aiactdocs render my-system.yaml -o docs-out
```

`render` writes two Markdown files:

* `technical_documentation.md`: pre-classification, obligations as a
  checklist and the 24 content sections of Annex IV, with open sections
  marked as TODO. See [the example](examples/output/technical_documentation.md).
* `model_card.md`: purpose, data, metrics per group, limitations, owner.
  See [the example](examples/output/model_card.md).

## How the classification works

The logic follows the structure of the regulation, in this order:

1. **Prohibited practices (Art. 5)**: any match ends the check.
2. **High-risk (Art. 6)**: safety component of an Annex I product, or a use
   case from Annex III. For finance and insurance the relevant points are
   5(b) creditworthiness and 5(c) risk assessment and pricing in life and
   health insurance.
3. **Art. 6(3) derogation**: an Annex III system is not high-risk if it only
   performs a narrow procedural or preparatory task, unless it profiles
   natural persons.
4. **Transparency (Art. 50)**: chatbots, synthetic content, emotion
   recognition, deep fakes.
5. Obligations differ for **providers** and **deployers** (for example the
   fundamental rights impact assessment under Art. 27 for deployers of credit
   scoring and life and health insurance pricing).

The codes, labels, obligations and dates live in one data file,
[`catalog.yaml`](src/aiactdocs/catalog.yaml). It reflects Regulation (EU)
2024/1689 as amended by the AI Omnibus (Official Journal, 24 July 2026), which
moved the Annex III high-risk obligations to 2 December 2027 and Annex I to
2 August 2028. When the law or guidance changes, only that file needs an update.

## Use in CI

Put a `system.yaml` next to each model and run `aiactdocs check` in the
pipeline. A change of the risk level or a drop in documentation coverage then
shows up in code review, where the model changes too.

## Limits

* The tool does not decide; the person filling in the YAML does. It makes
  that decision explicit, traceable and versioned.
* The labels are shortened. Always read the official text, and involve legal
  and compliance for the final assessment.
* Sector rules come on top: for example supervisory expectations of BaFin or
  FINMA, the GDPR, or the EU rule that insurers may not use sex as a pricing
  factor.

This is not legal advice.

## Background

I set up a Trusted AI framework for a financial services data science unit
and its clients (accountability, data integrity, explainability, fairness,
privacy, robustness, security and transparency) and have built ML systems for
underwriting and claims in insurance. This repository is an independent,
open implementation of the documentation part of that work. It contains no
code or material from client projects.

## Development

```bash
pip install -e ".[dev]"
ruff check .
pytest -q
```

## License

MIT
