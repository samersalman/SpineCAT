# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

SpineCAT is an independent, spine-specific Computer Adaptive Test (CAT) for measuring physical function. It uses Samejima's Graded Response Model (GRM) with Expected A Posteriori (EAP) scoring and Maximum Fisher Information (MFI) item selection. The item bank contains 50 original items across 9 subdomains with simulated IRT parameters (seed=42). Not a git repo yet.

## Commands

```bash
# Run tests
python -m pytest

# Run a single test file
python -m pytest tests/test_grm.py

# Run the interactive CAT CLI
python run_cat.py
python run_cat.py --content-balance --max-items 8 --se-threshold 0.25

# Monte Carlo validation (1000 simulated respondents)
python scripts/monte_carlo_validation.py

# Regenerate IRT parameters (overwrites item_bank/items_v1.json)
python scripts/generate_params.py --seed 42

# Regenerate test fixtures after changing scoring code
python scripts/compute_reference_values.py
```

## Architecture

Two packages, one CLI entry point:

- **`cat_engine/`** — Core IRT/CAT engine. All math operates on 0-indexed responses (0-4) and the theta metric.
  - `grm.py` — Boundary curves, category probabilities, log-likelihood (Samejima GRM)
  - `scoring.py` — EAP estimation via numerical quadrature (81 points, N(0,1) prior)
  - `information.py` — Fisher information via central-difference approximation
  - `selection.py` — MFI item selection with optional content balancing (10% tolerance band)
  - `stopping.py` — Configurable stopping rules (min/max items + SE threshold)
  - `item_bank.py` — Loads `item_bank/items_v1.json`, serves items in two formats: slim (id, a, thresholds) for engine functions, full (with stem, subdomain, response_options) for display
  - `session.py` — Stateful orchestrator that ties the above together into a complete CAT session

- **`scoring/`** — Clinical reporting layer. Operates on the T-score metric (mean=50, SD=10).
  - `t_score.py` — Theta-to-T-score conversion, confidence intervals, reliability
  - `change_score.py` — Pre/post comparison, Reliable Change Index (RCI), MCID classification (provisional MCID = 5 T-score points)

- **`run_cat.py`** — Interactive CLI. Collects 1-5 responses, saves results to `data/responses/session_*.json`.

## Key conventions

- **Response scale**: Users see 1-5 ("Unable to do" through "Without any difficulty"). Internally, the IRT engine uses 0-4. Conversion happens in `CATSession.record_response()`.
- **Item format contract**: CAT engine functions expect slim dicts `{"id", "a", "thresholds"}`. Full metadata is only for display. `ItemBank._to_engine_format()` handles conversion.
- **SE is always theta-scale** in the engine. Multiply by 10 for T-score SE.
- **Item bank schema**: `item_bank/schema.json` validates `items_v1.json` if `jsonschema` is installed (optional dependency).
- IRT parameters are currently simulated. The plan (`spine-CAT-plan-v1.md`) outlines future calibration with real patient data.
