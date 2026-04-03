# SpineCAT

A spine-specific Computer Adaptive Test for measuring physical function.

SpineCAT is an independent CAT system built on Samejima's Graded Response Model (GRM) with Expected A Posteriori (EAP) scoring and Maximum Fisher Information (MFI) item selection. The item bank contains 50 original items across 9 subdomains with simulated IRT parameters.

[Live Demo](https://your-app.streamlit.app)

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## CLI Usage

```bash
python run_cat.py
python run_cat.py --content-balance --max-items 8 --se-threshold 0.25
```

## Project Structure

| Path | Description |
|------|-------------|
| `app.py` | Streamlit web app |
| `run_cat.py` | CLI runner |
| `cat_engine/` | Core IRT/CAT engine (GRM, EAP scoring, MFI selection, stopping rules) |
| `scoring/` | Clinical reporting (T-scores, confidence intervals, reliability) |
| `item_bank/` | 50-item bank with IRT parameters |
| `tests/` | pytest test suite |
| `scripts/` | Utilities (Monte Carlo validation, parameter generation) |

## Tests

```bash
python -m pytest
```

## Monte Carlo Validation

```bash
python scripts/monte_carlo_validation.py
```

## Disclaimer

This is a research prototype. It is not FDA-cleared or validated for clinical use. IRT parameters are currently simulated. See the project plan for the roadmap toward calibration with real patient data.

## License

See [LICENSE](LICENSE) for details.
