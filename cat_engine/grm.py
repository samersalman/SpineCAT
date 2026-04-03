"""
Graded Response Model (GRM) — Samejima (1969)

Implements the polytomous IRT model used by PROMIS and SpineCAT.
Each item has a discrimination parameter `a` and K-1 threshold (difficulty)
parameters for K response categories (e.g., 4 thresholds for 5 categories).

All public functions accept both scalar and numpy-array theta inputs.
"""

import numpy as np


def boundary_curve(theta, a, b):
    """
    Boundary (operating) characteristic curve P*(theta).

    P*(theta | a, b) = 1 / (1 + exp(-a * (theta - b)))

    Parameters
    ----------
    theta : float or np.ndarray
        Latent trait value(s).
    a : float
        Discrimination (slope) parameter.
    b : float
        Threshold (location / difficulty) parameter.

    Returns
    -------
    float or np.ndarray
        Probability of responding *at or above* the boundary.
    """
    theta = np.asarray(theta, dtype=np.float64)
    z = a * (theta - b)
    return 1.0 / (1.0 + np.exp(-z))


def category_probabilities(theta, a, thresholds):
    """
    Compute the probability of each response category under the GRM.

    For K+1 categories (k = 0, 1, …, K) with K thresholds [b1, …, bK]:
        P(X = 0 | theta)  = 1 - P*(b1)
        P(X = k | theta)  = P*(bk) - P*(bk+1)   for 0 < k < K
        P(X = K | theta)  = P*(bK)

    Parameters
    ----------
    theta : float or np.ndarray
        Latent trait value(s).
    a : float
        Discrimination parameter.
    thresholds : list[float] or np.ndarray
        Ordered threshold parameters [b1, b2, …, bK].  Must be in
        non-decreasing order; K thresholds yield K+1 categories.

    Returns
    -------
    np.ndarray
        Shape (K+1,) if theta is scalar, or (K+1, len(theta)) if theta
        is an array.  Each column sums to 1.0 (within floating-point
        tolerance).
    """
    theta = np.asarray(theta, dtype=np.float64)
    thresholds = np.asarray(thresholds, dtype=np.float64)
    K = len(thresholds)  # number of thresholds; categories = K + 1

    # Compute all boundary curves: shape (K,) or (K, len(theta))
    P_star = np.array([boundary_curve(theta, a, bk) for bk in thresholds])

    # Build category probabilities
    #   Prepend P*(b0) = 1.0, append P*(bK+1) = 0.0  (virtual boundaries)
    if theta.ndim == 0:
        ones = np.array([1.0])
        zeros = np.array([0.0])
    else:
        ones = np.ones((1,) + theta.shape)
        zeros = np.zeros((1,) + theta.shape)

    P_star_ext = np.concatenate([ones, P_star, zeros], axis=0)

    # P(X = k) = P*(bk) - P*(bk+1)  for k = 0 … K
    probs = P_star_ext[:-1] - P_star_ext[1:]

    # Clip tiny negatives that arise from floating-point arithmetic
    probs = np.clip(probs, 0.0, None)

    return probs


def log_likelihood(response, theta, a, thresholds):
    """
    Log-likelihood of an observed response category given theta.

    Parameters
    ----------
    response : int
        Observed response category (0-indexed: 0, 1, …, K).
    theta : float or np.ndarray
        Latent trait value(s).
    a : float
        Discrimination parameter.
    thresholds : list[float]
        Threshold parameters.

    Returns
    -------
    float or np.ndarray
        log P(X = response | theta, a, thresholds).
    """
    probs = category_probabilities(theta, a, thresholds)
    p = probs[response]

    # Guard against log(0)
    p = np.clip(p, 1e-15, None)
    return np.log(p)
