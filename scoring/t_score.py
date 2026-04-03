"""
T-Score Transformation for SpineCAT
====================================

Converts between the IRT theta metric and the T-score metric used
for clinical reporting (population mean = 50, SD = 10).

API summary (for session orchestrator):
    score = TScore(theta=0.5, se=0.28)
    score.t_score        # 55.0
    score.ci_lower       # T-score lower bound (95% CI)
    score.ci_upper       # T-score upper bound (95% CI)
    score.reliability    # marginal reliability = 1 - se^2
    score.to_dict()      # JSON-safe dictionary

Standalone helpers:
    theta_to_tscore(theta)              -> float
    tscore_to_theta(tscore)             -> float
    confidence_interval(theta, se)      -> (lower_T, upper_T)

Important:
    - SE is always on the theta scale in the constructor.
    - T-score = 10 * theta + 50.
    - Confidence intervals are computed in theta space then
      converted to T-score space.
"""

import numpy as np
from scipy.stats import norm


# ------------------------------------------------------------------
# Standalone conversion functions
# ------------------------------------------------------------------

def theta_to_tscore(theta):
    """
    Convert theta (IRT metric) to T-score (clinical metric).

    T = 10 * theta + 50

    Parameters
    ----------
    theta : float or np.ndarray

    Returns
    -------
    float or np.ndarray
    """
    return 10.0 * theta + 50.0


def tscore_to_theta(tscore):
    """
    Convert T-score back to theta.

    theta = (T - 50) / 10

    Parameters
    ----------
    tscore : float or np.ndarray

    Returns
    -------
    float or np.ndarray
    """
    return (tscore - 50.0) / 10.0


def confidence_interval(theta, se, confidence=0.95):
    """
    Compute a symmetric confidence interval in the T-score metric.

    Steps:
        1. z = norm.ppf((1 + confidence) / 2)
        2. theta_lower = theta - z * se
           theta_upper = theta + z * se
        3. Convert both bounds to T-score scale.

    Parameters
    ----------
    theta : float
        Current theta estimate.
    se : float
        Standard error of theta (theta metric).
    confidence : float
        Confidence level (default 0.95).

    Returns
    -------
    (lower_T, upper_T) : tuple[float, float]
        Confidence interval bounds on the T-score scale.
    """
    z = norm.ppf((1.0 + confidence) / 2.0)
    theta_lower = theta - z * se
    theta_upper = theta + z * se
    return theta_to_tscore(theta_lower), theta_to_tscore(theta_upper)


# ------------------------------------------------------------------
# TScore class
# ------------------------------------------------------------------

class TScore:
    """
    Holds a scored result: theta, SE, T-score, confidence interval,
    and marginal reliability.

    Parameters
    ----------
    theta : float
        EAP (or other) theta estimate.
    se : float
        Standard error of theta (theta metric).
    confidence : float
        Confidence level for the interval (default 0.95).
    """

    def __init__(self, theta, se, confidence=0.95):
        self.theta = float(theta)
        self.se = float(se)
        self.confidence = float(confidence)

        # Derived quantities
        self.t_score = theta_to_tscore(self.theta)
        self.ci_lower, self.ci_upper = confidence_interval(
            self.theta, self.se, self.confidence
        )

        # Marginal reliability: 1 - SE^2
        # (Assumes the prior variance is 1.0 — standard normal prior.)
        self.reliability = 1.0 - self.se ** 2

    def __repr__(self):
        return (
            f"TScore(T={self.t_score:.1f}, "
            f"95%CI=[{self.ci_lower:.1f}, {self.ci_upper:.1f}], "
            f"theta={self.theta:.3f}, "
            f"SE={self.se:.3f}, "
            f"rel={self.reliability:.3f})"
        )

    def to_dict(self):
        """Return a JSON-serializable dictionary of all score components."""
        return {
            "theta": round(self.theta, 4),
            "se": round(self.se, 4),
            "t_score": round(self.t_score, 1),
            "ci_lower": round(self.ci_lower, 1),
            "ci_upper": round(self.ci_upper, 1),
            "confidence": self.confidence,
            "reliability": round(self.reliability, 4),
        }
