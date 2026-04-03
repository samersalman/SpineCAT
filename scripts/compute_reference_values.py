#!/usr/bin/env python3
"""
Compute reference values for tests/fixtures/reference_values.json

Run from project root:
    python3 scripts/compute_reference_values.py
"""
import json
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cat_engine.scoring import eap_estimate

items = [
    {"id": "SPINE01", "a": 2.5, "thresholds": [-2.0, -0.5, 1.0, 2.5]},
    {"id": "SPINE02", "a": 1.8, "thresholds": [-1.5, -0.2, 0.8, 2.0]},
    {"id": "SPINE03", "a": 3.0, "thresholds": [-2.5, -1.0, 0.5, 1.5]},
    {"id": "SPINE04", "a": 2.2, "thresholds": [-1.0,  0.3, 1.2, 2.8]},
]

cases = [
    ("all_middle",  [2, 2, 2, 2]),
    ("all_highest", [4, 4, 4, 4]),
    ("all_lowest",  [0, 0, 0, 0]),
    ("mixed_pattern", [0, 1, 3, 4]),
]

test_cases = []
for label, resps in cases:
    responses = [(items[i], r) for i, r in enumerate(resps)]
    theta, se = eap_estimate(responses)
    print(f"{label:20s}  theta={theta:+.6f}  SE={se:.6f}")
    test_cases.append({
        "label": label,
        "responses": resps,
        "expected_theta": round(theta, 4),
        "expected_se": round(se, 4),
        "theta_tolerance": 0.05,
        "se_tolerance": 0.05,
    })

ref = {
    "description": "Pre-computed reference values for SpineCAT GRM/EAP known-answer tests",
    "items": items,
    "test_cases": test_cases,
}

out_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "tests", "fixtures", "reference_values.json")
with open(out_path, "w") as f:
    json.dump(ref, f, indent=2)
    f.write("\n")

print(f"\nWrote {out_path}")
