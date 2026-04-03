"""
Fisher Information for the Graded Response Model — SpineCAT
============================================================

Computes Fisher information I(theta) for individual items and for the
full set of administered items.  Information quantifies how precisely
an item (or test) measures at a given theta — higher information means
smaller standard errors.

The GRM Fisher information formula:

    I(theta) = sum_{k=0}^{K}  [ P'_k(theta) ]^2  /  P_k(theta)

where P_k is the probability of response category k and P'_k is its
derivative with respect to theta.  We compute P'_k via the central
difference approximation:

    P'_k(theta) ≈ [ P_k(theta + h) - P_k(theta - h) ] / (2h)

with h = 1e-5.  This is numerically stable and avoids implementing
the analytic derivative chain through boundary curves.

API summary (for session orchestrator):
    info  = item_information(theta, a, thresholds)    # single item
    total = test_information(theta, administered)      # sum over items
"""

import numpy as np

from .grm import category_probabilities


# Step size for numerical differentiation (central difference).
_H = 1e-5

# Floor for category probabilities — prevents division by zero.
_P_FLOOR = 1e-15


def item_information(theta, a, thresholds):
    """
    Fisher information for a single GRM item at the given theta value(s).

    I(theta) = sum_{k=0}^{K}  [ P'_k(theta) ]^2  /  P_k(theta)

    Parameters
    ----------
    theta : float or array-like
        Latent trait value(s) at which to evaluate information.
        Scalar input returns a scalar; array input returns an array of
        the same shape.
    a : float
        Item discrimination (slope) parameter.
    thresholds : list[float]
        Ordered threshold (difficulty) parameters [b1, b2, …, bK].
        For 5 response categories, K = 4.

    Returns
    -------
    float or np.ndarray
        Fisher information value(s).  Always non-negative.

    Examples
    --------
    >>> item_information(0.0, 1.5, [-1.0, -0.3, 0.3, 1.0])
    0.548...
    >>> item_information([-1, 0, 1], 2.0, [-1.5, -0.5, 0.5, 1.5])
    array([...])
    """
    theta = np.asarray(theta, dtype=np.float64)
    scalar_input = theta.ndim == 0

    # Category probabilities at theta, theta+h, theta-h
    # Shape of each: (K+1,) for scalar theta, or (K+1, len(theta)) for array
    P = category_probabilities(theta, a, thresholds)
    P_plus = category_probabilities(theta + _H, a, thresholds)
    P_minus = category_probabilities(theta - _H, a, thresholds)

    # Central-difference derivative: P'_k ≈ (P_k(theta+h) - P_k(theta-h)) / 2h
    dP = (P_plus - P_minus) / (2.0 * _H)

    # Guard against division by zero
    P_safe = np.clip(P, _P_FLOOR, None)

    # Fisher information: sum over categories of (P'_k)^2 / P_k
    info = np.sum(dP ** 2 / P_safe, axis=0)

    if scalar_input:
        return float(info)
    return info


def test_information(theta, administered_items):
    """
    Total Fisher information at theta from all administered items.

    Under local independence, test information is the sum of individual
    item information values:

        I_test(theta) = sum_{i in administered} I_i(theta)

    Parameters
    ----------
    theta : float or array-like
        Latent trait value(s).
    administered_items : list[dict]
        Items already administered.  Each dict must have keys
        ``'a'`` (float) and ``'thresholds'`` (list[float]).

    Returns
    -------
    float or np.ndarray
        Total test information.  Returns 0.0 if administered_items is
        empty.

    Examples
    --------
    >>> items = [
    ...     {"id": "SC001", "a": 1.5, "thresholds": [-1, -0.3, 0.3, 1]},
    ...     {"id": "SC002", "a": 2.0, "thresholds": [-0.5, 0, 0.5, 1.2]},
    ... ]
    >>> test_information(0.0, items)
    1.58...
    """
    theta = np.asarray(theta, dtype=np.float64)
    scalar_input = theta.ndim == 0

    if not administered_items:
        return 0.0 if scalar_input else np.zeros_like(theta, dtype=np.float64)

    total = np.zeros_like(theta, dtype=np.float64)
    for item in administered_items:
        total = total + item_information(theta, item["a"], item["thresholds"])

    if scalar_input:
        return float(total)
    return total
