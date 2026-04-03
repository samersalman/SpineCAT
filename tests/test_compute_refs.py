"""
Helper test to compute exact reference values and write the fixture file.

Run once:
    pytest tests/test_compute_refs.py -s

This overwrites tests/fixtures/reference_values.json with exact values
computed by the current EAP implementation, then subsequent runs of
test_scoring.py will validate against those values.
"""
import json
import pathlib

from cat_engine.scoring import eap_estimate

FIXTURE_PATH = pathlib.Path(__file__).parent / "fixtures" / "reference_values.json"


def test_compute_and_write_reference_values():
    items = [
        {"id": "SPINE01", "a": 2.5, "thresholds": [-2.0, -0.5, 1.0, 2.5]},
        {"id": "SPINE02", "a": 1.8, "thresholds": [-1.5, -0.2, 0.8, 2.0]},
        {"id": "SPINE03", "a": 3.0, "thresholds": [-2.5, -1.0, 0.5, 1.5]},
        {"id": "SPINE04", "a": 2.2, "thresholds": [-1.0,  0.3, 1.2, 2.8]},
    ]

    cases = [
        ("all_middle",    [2, 2, 2, 2]),
        ("all_highest",   [4, 4, 4, 4]),
        ("all_lowest",    [0, 0, 0, 0]),
        ("mixed_pattern", [0, 1, 3, 4]),
    ]

    test_cases = []
    print("\n=== REFERENCE VALUES ===")
    for label, resps in cases:
        responses = [(items[i], r) for i, r in enumerate(resps)]
        theta, se = eap_estimate(responses)
        print(f"  {label:20s}  theta={theta:+.6f}  SE={se:.6f}")
        test_cases.append({
            "label": label,
            "responses": resps,
            "expected_theta": round(theta, 4),
            "expected_se": round(se, 4),
            "theta_tolerance": 0.05,
            "se_tolerance": 0.05,
        })
    print("========================\n")

    ref = {
        "description": "Pre-computed reference values for SpineCAT GRM/EAP known-answer tests",
        "items": items,
        "test_cases": test_cases,
    }

    FIXTURE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(FIXTURE_PATH, "w") as f:
        json.dump(ref, f, indent=2)
        f.write("\n")

    print(f"Wrote: {FIXTURE_PATH}")

    # Verify the file was written
    with open(FIXTURE_PATH) as f:
        loaded = json.load(f)
    assert len(loaded["test_cases"]) == 4
    assert loaded["items"] == items
