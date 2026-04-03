"""
Expected A Posteriori (EAP) theta estimation for SpineCAT.

Uses numerical quadrature with a standard-normal prior to compute
the posterior mean and standard error of the latent trait theta,
given a set of item responses scored under the Graded Response Model.
"""

import numpy as np
from scipy.stats import norm

from .grm import log_likelihood


# ---------------------------------------------------------------------------
# Quadrature grid: 81 points from -4.0 to +4.0 (step 0.1)
# ---------------------------------------------------------------------------
QUAD_POINTS = np.linspace(-4.0, 4.0, 81)   # shape (81,)
QUAD_PRIOR = norm.pdf(QUAD_POINTS, loc=0.0, scale=1.0)  # N(0,1) prior


def eap_estimate(responses, items=None):
    """
    Compute the Expected A Posteriori (EAP) estimate of theta.

    Parameters
    ----------
    responses : list[tuple[dict, int]]
        Each element is (item, response_value) where
            item  = {"id": str, "a": float, "thresholds": [b1, b2, b3, b4]}
            response_value = int in {0, 1, 2, 3, 4}
        The `items` parameter is ignored when responses contains the item
        dicts directly (kept for API flexibility).
    items : ignored
        Reserved for alternative calling conventions.

    Returns
    -------
    (theta_hat, se) : tuple[float, float]
        theta_hat — posterior mean (EAP estimate)
        se        — posterior standard deviation (analogue of SEM)

    Notes
    -----
    Uses the log-sum-exp trick for numerical stability when combining
    many log-likelihoods.
    """
    quad = QUAD_POINTS          # (Q,)
    log_prior = np.log(QUAD_PRIOR)  # (Q,)

    # Accumulate log-likelihoods over all administered items
    log_lik = np.zeros_like(quad)   # (Q,)
    for item, resp in responses:
        a = item["a"]
        thresholds = item["thresholds"]
        log_lik += log_likelihood(resp, quad, a, thresholds)

    # Unnormalised log-posterior = log-prior + log-likelihood
    log_post = log_prior + log_lik

    # Log-sum-exp trick: shift by max to avoid overflow / underflow
    max_log_post = np.max(log_post)
    posterior = np.exp(log_post - max_log_post)  # unnormalised but stable

    # Normalise
    total = np.sum(posterior)
    posterior /= total          # now sums to 1.0

    # EAP estimate (posterior mean)
    theta_hat = np.sum(quad * posterior)

    # Posterior standard deviation (SE)
    se = np.sqrt(np.sum((quad - theta_hat) ** 2 * posterior))

    return float(theta_hat), float(se)
