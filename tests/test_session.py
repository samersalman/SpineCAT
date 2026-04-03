"""
Tests for cat_engine.session — CATSession orchestrator
"""

import numpy as np
import pytest

from cat_engine.grm import category_probabilities
from cat_engine.item_bank import ItemBank
from cat_engine.session import CATSession
from cat_engine.stopping import StoppingRule


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

ITEMS_PATH = "item_bank/items_v1.json"


@pytest.fixture
def bank():
    """Load the real item bank."""
    return ItemBank(ITEMS_PATH)


@pytest.fixture
def default_session(bank):
    """A session with default stopping rule."""
    return CATSession(bank)


# ---------------------------------------------------------------------------
# Helper: run a session with a fixed response pattern
# ---------------------------------------------------------------------------

def run_session_with_fixed_response(bank, response_value, stopping_rule=None):
    """
    Run a complete CAT session where every item is answered with the
    same response value (1-5 scale).

    Returns the final results dict.
    """
    session = CATSession(bank, stopping_rule=stopping_rule)
    while True:
        item = session.get_next_item()
        if item is None:
            break
        result = session.record_response(item["id"], response_value)
        if result["is_complete"]:
            break
    return session.get_results()


# ---------------------------------------------------------------------------
# Test: session completes
# ---------------------------------------------------------------------------

class TestSessionCompletion:
    def test_session_reaches_completion_middle_responses(self, bank):
        """A session with all-middle responses should reach is_complete=True."""
        results = run_session_with_fixed_response(bank, response_value=3)
        assert results["stop_reason"] is not None

    def test_session_reaches_completion_high_responses(self, bank):
        """A session with all-high responses should complete."""
        results = run_session_with_fixed_response(bank, response_value=5)
        assert results["stop_reason"] is not None

    def test_session_reaches_completion_low_responses(self, bank):
        """A session with all-low responses should complete."""
        results = run_session_with_fixed_response(bank, response_value=1)
        assert results["stop_reason"] is not None


# ---------------------------------------------------------------------------
# Test: item count within bounds
# ---------------------------------------------------------------------------

class TestItemCountBounds:
    def test_at_least_min_items_middle(self, bank):
        """Should administer at least min_items (default 4)."""
        rule = StoppingRule(min_items=4, max_items=12, se_threshold=0.30)
        results = run_session_with_fixed_response(bank, 3, stopping_rule=rule)
        assert results["n_items"] >= 4

    def test_at_most_max_items_middle(self, bank):
        """Should not exceed max_items."""
        rule = StoppingRule(min_items=4, max_items=12, se_threshold=0.30)
        results = run_session_with_fixed_response(bank, 3, stopping_rule=rule)
        assert results["n_items"] <= 12

    def test_at_least_min_items_high(self, bank):
        """Even with all-5 responses, must give at least min_items."""
        rule = StoppingRule(min_items=4, max_items=12, se_threshold=0.30)
        results = run_session_with_fixed_response(bank, 5, stopping_rule=rule)
        assert results["n_items"] >= 4

    def test_at_most_max_items_low(self, bank):
        """All-1 responses should still not exceed max_items."""
        rule = StoppingRule(min_items=4, max_items=12, se_threshold=0.30)
        results = run_session_with_fixed_response(bank, 1, stopping_rule=rule)
        assert results["n_items"] <= 12

    def test_custom_min_max(self, bank):
        """Custom min/max should be respected."""
        rule = StoppingRule(min_items=3, max_items=6, se_threshold=0.10)
        results = run_session_with_fixed_response(bank, 3, stopping_rule=rule)
        assert 3 <= results["n_items"] <= 6


# ---------------------------------------------------------------------------
# Test: results contain all expected keys
# ---------------------------------------------------------------------------

class TestResultsKeys:
    EXPECTED_KEYS = {
        "theta", "se", "t_score", "ci_lower", "ci_upper",
        "reliability", "n_items", "stop_reason", "administered_items",
    }

    def test_results_keys_present(self, bank):
        """get_results() should contain all expected keys."""
        results = run_session_with_fixed_response(bank, 3)
        for key in self.EXPECTED_KEYS:
            assert key in results, f"Missing key: {key}"

    def test_administered_items_structure(self, bank):
        """Each administered item entry should have expected sub-keys."""
        results = run_session_with_fixed_response(bank, 3)
        for entry in results["administered_items"]:
            assert "item_id" in entry
            assert "stem" in entry
            assert "subdomain" in entry
            assert "response" in entry


# ---------------------------------------------------------------------------
# Test: T-score in reasonable range
# ---------------------------------------------------------------------------

class TestTScoreRange:
    def test_middle_responses_tscore(self, bank):
        """All-middle responses: T-score should be roughly near 50 (within 20-80)."""
        results = run_session_with_fixed_response(bank, 3)
        assert 20 <= results["t_score"] <= 80, (
            f"T-score {results['t_score']} outside expected range for middle responses"
        )

    def test_high_responses_tscore(self, bank):
        """All-5 responses: T-score should be high (extreme responses can exceed 80)."""
        results = run_session_with_fixed_response(bank, 5)
        assert results["t_score"] > 60, (
            f"T-score {results['t_score']} unexpectedly low for all-high responses"
        )

    def test_low_responses_tscore(self, bank):
        """All-1 responses: T-score should be low (extreme responses can go below 20)."""
        results = run_session_with_fixed_response(bank, 1)
        assert results["t_score"] < 40, (
            f"T-score {results['t_score']} unexpectedly high for all-low responses"
        )

    def test_high_greater_than_low(self, bank):
        """All-5 T-score should be higher than all-1 T-score."""
        results_high = run_session_with_fixed_response(bank, 5)
        results_low = run_session_with_fixed_response(bank, 1)
        assert results_high["t_score"] > results_low["t_score"]


# ---------------------------------------------------------------------------
# Test: simulated probabilistic responses
# ---------------------------------------------------------------------------

class TestSimulatedResponses:
    def test_simulated_session_completes(self, bank):
        """A session with GRM-based simulated responses should complete."""
        rng = np.random.default_rng(123)
        true_theta = 0.5
        session = CATSession(bank)

        while True:
            item = session.get_next_item()
            if item is None:
                break
            # Simulate response from GRM
            probs = category_probabilities(true_theta, item["a"], item["thresholds"])
            probs = np.asarray(probs).flatten()
            probs = probs / probs.sum()
            category = rng.choice(len(probs), p=probs)
            response = int(category) + 1  # convert 0-4 to 1-5
            result = session.record_response(item["id"], response)
            if result["is_complete"]:
                break

        results = session.get_results()
        assert results["n_items"] >= 4
        assert results["stop_reason"] is not None


# ---------------------------------------------------------------------------
# Test: error handling
# ---------------------------------------------------------------------------

class TestSessionErrors:
    def test_invalid_response_too_low(self, bank):
        """Responses below 1 should raise ValueError."""
        session = CATSession(bank)
        item = session.get_next_item()
        with pytest.raises(ValueError):
            session.record_response(item["id"], 0)

    def test_invalid_response_too_high(self, bank):
        """Responses above 5 should raise ValueError."""
        session = CATSession(bank)
        item = session.get_next_item()
        with pytest.raises(ValueError):
            session.record_response(item["id"], 6)

    def test_record_after_complete_raises(self, bank):
        """Recording a response after session is complete should raise."""
        results = run_session_with_fixed_response(bank, 3)
        # We need a fresh session to test this properly
        rule = StoppingRule(min_items=1, max_items=1, se_threshold=0.01)
        session = CATSession(bank, stopping_rule=rule)
        item = session.get_next_item()
        session.record_response(item["id"], 3)
        # Session should now be complete (max_items=1)
        with pytest.raises(RuntimeError):
            # Try to record another response
            session.record_response("SC002", 3)
