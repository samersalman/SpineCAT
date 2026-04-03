"""
Tests for cat_engine.grm — Graded Response Model
"""

import numpy as np
import pytest

from cat_engine.grm import boundary_curve, category_probabilities, log_likelihood


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

# Typical spine-item parameters: high discrimination, ordered thresholds
ITEM_A = 2.5
ITEM_THRESHOLDS = [-2.0, -0.5, 1.0, 2.5]

THETA_GRID = [-3.0, -1.0, 0.0, 1.0, 3.0]


# ---------------------------------------------------------------------------
# boundary_curve tests
# ---------------------------------------------------------------------------

class TestBoundaryCurve:
    def test_returns_half_when_theta_equals_b(self):
        """P*(theta=b) must equal 0.5 for any a and b."""
        for a in [0.5, 1.0, 2.5, 5.0]:
            for b in [-2.0, 0.0, 1.5, 3.0]:
                assert boundary_curve(b, a, b) == pytest.approx(0.5, abs=1e-12)

    def test_monotonically_increasing(self):
        """P*(theta) is monotonically increasing in theta for a > 0."""
        thetas = np.linspace(-4, 4, 100)
        p = boundary_curve(thetas, 2.5, 0.0)
        assert np.all(np.diff(p) > 0)

    def test_range_zero_to_one(self):
        """Output should always be in (0, 1)."""
        thetas = np.linspace(-10, 10, 200)
        p = boundary_curve(thetas, 2.5, 1.0)
        assert np.all(p > 0.0)
        assert np.all(p < 1.0)

    def test_scalar_input(self):
        """Should work with a plain float."""
        result = boundary_curve(0.0, 1.0, 0.0)
        assert result == pytest.approx(0.5)

    def test_array_input(self):
        """Should return an array when given array input."""
        thetas = np.array([-1.0, 0.0, 1.0])
        result = boundary_curve(thetas, 1.0, 0.0)
        assert result.shape == (3,)
        assert result[1] == pytest.approx(0.5)

    def test_symmetry_around_b(self):
        """P*(b + d) + P*(b - d) = 1 for logistic."""
        a, b = 2.5, 1.0
        for d in [0.5, 1.0, 2.0]:
            p_plus = boundary_curve(b + d, a, b)
            p_minus = boundary_curve(b - d, a, b)
            assert (p_plus + p_minus) == pytest.approx(1.0, abs=1e-12)


# ---------------------------------------------------------------------------
# category_probabilities tests
# ---------------------------------------------------------------------------

class TestCategoryProbabilities:
    def test_sum_to_one_scalar(self):
        """Category probabilities must sum to 1 for any scalar theta."""
        for theta in THETA_GRID:
            probs = category_probabilities(theta, ITEM_A, ITEM_THRESHOLDS)
            assert np.sum(probs) == pytest.approx(1.0, abs=1e-12)

    def test_sum_to_one_array(self):
        """Category probabilities must sum to 1 for array theta."""
        thetas = np.array(THETA_GRID)
        probs = category_probabilities(thetas, ITEM_A, ITEM_THRESHOLDS)
        # probs shape: (5, len(thetas))
        col_sums = np.sum(probs, axis=0)
        np.testing.assert_allclose(col_sums, 1.0, atol=1e-12)

    def test_all_non_negative(self):
        """No probability should be negative."""
        for theta in np.linspace(-5, 5, 50):
            probs = category_probabilities(theta, ITEM_A, ITEM_THRESHOLDS)
            assert np.all(probs >= 0.0)

    def test_correct_number_of_categories(self):
        """4 thresholds → 5 categories."""
        probs = category_probabilities(0.0, ITEM_A, ITEM_THRESHOLDS)
        assert probs.shape[0] == 5

    def test_extreme_low_theta(self):
        """At very low theta, lowest category should dominate."""
        probs = category_probabilities(-10.0, ITEM_A, ITEM_THRESHOLDS)
        assert probs[0] > 0.99

    def test_extreme_high_theta(self):
        """At very high theta, highest category should dominate."""
        probs = category_probabilities(10.0, ITEM_A, ITEM_THRESHOLDS)
        assert probs[-1] > 0.99

    def test_known_value_at_first_threshold(self):
        """At theta = b1, P*(b1) = 0.5, so P(X>=1) = 0.5 and P(X=0) = 0.5."""
        b1 = ITEM_THRESHOLDS[0]
        probs = category_probabilities(b1, ITEM_A, ITEM_THRESHOLDS)
        assert probs[0] == pytest.approx(0.5, abs=1e-6)

    def test_symmetry_with_symmetric_thresholds(self):
        """If thresholds are symmetric about 0 and theta=0, probabilities
        should be symmetric (reversed)."""
        sym_thresholds = [-1.5, -0.5, 0.5, 1.5]
        probs = category_probabilities(0.0, 2.0, sym_thresholds)
        # P(X=0|0) should equal P(X=4|0), P(X=1|0)==P(X=3|0)
        assert probs[0] == pytest.approx(probs[4], abs=1e-12)
        assert probs[1] == pytest.approx(probs[3], abs=1e-12)


# ---------------------------------------------------------------------------
# log_likelihood tests
# ---------------------------------------------------------------------------

class TestLogLikelihood:
    def test_returns_negative(self):
        """Log of a probability is always <= 0."""
        for resp in range(5):
            ll = log_likelihood(resp, 0.0, ITEM_A, ITEM_THRESHOLDS)
            assert ll <= 0.0

    def test_consistent_with_category_probabilities(self):
        """exp(log_likelihood) should match category_probabilities."""
        theta = 1.0
        probs = category_probabilities(theta, ITEM_A, ITEM_THRESHOLDS)
        for k in range(5):
            ll = log_likelihood(k, theta, ITEM_A, ITEM_THRESHOLDS)
            assert np.exp(ll) == pytest.approx(float(probs[k]), abs=1e-12)

    def test_array_theta(self):
        """Should work with array theta input."""
        thetas = np.array([-1.0, 0.0, 1.0])
        ll = log_likelihood(2, thetas, ITEM_A, ITEM_THRESHOLDS)
        assert ll.shape == (3,)
