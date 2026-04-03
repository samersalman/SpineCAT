"""
Tests for cat_engine.scoring — EAP theta estimation
"""

import json
import pathlib

import numpy as np
import pytest

from cat_engine.scoring import eap_estimate


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

FIXTURE_DIR = pathlib.Path(__file__).parent / "fixtures"


@pytest.fixture
def reference():
    """Load pre-computed reference values."""
    with open(FIXTURE_DIR / "reference_values.json") as f:
        return json.load(f)


@pytest.fixture
def items(reference):
    """Return the item bank from the reference fixture."""
    return reference["items"]


@pytest.fixture
def sample_items():
    """A small set of items with known parameters (independent of fixtures)."""
    return [
        {"id": "S01", "a": 2.5, "thresholds": [-2.0, -0.5, 1.0, 2.5]},
        {"id": "S02", "a": 1.8, "thresholds": [-1.5, -0.2, 0.8, 2.0]},
        {"id": "S03", "a": 3.0, "thresholds": [-2.5, -1.0, 0.5, 1.5]},
        {"id": "S04", "a": 2.2, "thresholds": [-1.0,  0.3, 1.2, 2.8]},
    ]


# ---------------------------------------------------------------------------
# Core EAP behaviour
# ---------------------------------------------------------------------------

class TestEAPBasicBehaviour:
    def test_all_middle_responses_near_zero(self, sample_items):
        """Responding in the middle category for every item should give
        theta close to 0 (within +-0.5 given these items)."""
        responses = [(item, 2) for item in sample_items]
        theta, se = eap_estimate(responses)
        assert -0.5 < theta < 0.5

    def test_all_highest_returns_high_theta(self, sample_items):
        """All-highest responses should push theta well above 1.5."""
        responses = [(item, 4) for item in sample_items]
        theta, se = eap_estimate(responses)
        assert theta > 1.5

    def test_all_lowest_returns_low_theta(self, sample_items):
        """All-lowest responses should push theta well below -1.5."""
        responses = [(item, 0) for item in sample_items]
        theta, se = eap_estimate(responses)
        assert theta < -1.5

    def test_se_is_positive(self, sample_items):
        """SE must always be positive."""
        responses = [(item, 2) for item in sample_items]
        _, se = eap_estimate(responses)
        assert se > 0.0

    def test_returns_float_pair(self, sample_items):
        """eap_estimate must return (float, float)."""
        responses = [(sample_items[0], 2)]
        theta, se = eap_estimate(responses)
        assert isinstance(theta, float)
        assert isinstance(se, float)


class TestEAPPrecisionGrowth:
    def test_se_decreases_with_more_items(self, sample_items):
        """Adding more items should reduce the posterior SE."""
        se_values = []
        responses = []
        for item in sample_items:
            responses.append((item, 2))
            _, se = eap_estimate(responses)
            se_values.append(se)

        # Each successive SE should be <= the previous one
        for i in range(1, len(se_values)):
            assert se_values[i] <= se_values[i - 1] + 1e-9, (
                f"SE did not decrease: {se_values}"
            )


# ---------------------------------------------------------------------------
# Reference-value tests (known-answer)
# ---------------------------------------------------------------------------

class TestEAPReferenceValues:
    def test_all_middle_reference(self, reference):
        case = next(c for c in reference["test_cases"] if c["label"] == "all_middle")
        items = reference["items"]
        responses = [(items[i], r) for i, r in enumerate(case["responses"])]
        theta, se = eap_estimate(responses)
        assert theta == pytest.approx(case["expected_theta"], abs=case["theta_tolerance"])
        assert se == pytest.approx(case["expected_se"], abs=case["se_tolerance"])

    def test_all_highest_reference(self, reference):
        case = next(c for c in reference["test_cases"] if c["label"] == "all_highest")
        items = reference["items"]
        responses = [(items[i], r) for i, r in enumerate(case["responses"])]
        theta, se = eap_estimate(responses)
        assert theta == pytest.approx(case["expected_theta"], abs=case["theta_tolerance"])
        assert se == pytest.approx(case["expected_se"], abs=case["se_tolerance"])

    def test_all_lowest_reference(self, reference):
        case = next(c for c in reference["test_cases"] if c["label"] == "all_lowest")
        items = reference["items"]
        responses = [(items[i], r) for i, r in enumerate(case["responses"])]
        theta, se = eap_estimate(responses)
        assert theta == pytest.approx(case["expected_theta"], abs=case["theta_tolerance"])
        assert se == pytest.approx(case["expected_se"], abs=case["se_tolerance"])

    def test_mixed_pattern_reference(self, reference):
        case = next(c for c in reference["test_cases"] if c["label"] == "mixed_pattern")
        items = reference["items"]
        responses = [(items[i], r) for i, r in enumerate(case["responses"])]
        theta, se = eap_estimate(responses)
        assert theta == pytest.approx(case["expected_theta"], abs=case["theta_tolerance"])
        assert se == pytest.approx(case["expected_se"], abs=case["se_tolerance"])
