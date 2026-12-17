# Model card: Underwriting Risk Score 2.1.0

**Intended purpose:** Supports underwriters in assessing the medical risk of applicants for term life insurance. The score proposes a risk class; the underwriter decides.

- **Intended users:** Underwriters of the life insurance department
- **Affected persons:** Applicants for term life insurance
- **Risk pre-classification (EU AI Act):** high

## Model type

Gradient-boosted trees (LightGBM) on structured application data

## Training data

180,000 historical applications 2015-2024 with underwriting decisions

## Evaluation data

Hold-out of 2024 applications, split by age band and sex

## Limitations

Not validated for applicants under 18 or sums insured above 2 million EUR.

## Fairness and bias checks

Sex is not used as a feature (EU unisex rule since 21.12.2012); score distributions per age band and sex reported quarterly.

## Owner / contact

Head of Underwriting Analytics

## Metrics

| Metric | Value | Dataset / group |
|---|---|---|
| AUC | 0.84 | hold-out 2024 |
| AUC | 0.81 | applicants aged 60+ |
| Agreement with underwriter | 91 % | pilot Q1 2025 |
