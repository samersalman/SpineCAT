"""
Change Score & MCID for SpineCAT — Pre/Post Comparison
======================================================

Computes the change between two test administrations, the reliable
change index (RCI), and classifies the change relative to a minimal
clinically important difference (MCID).

API summary (for session orchestrator):
    pre  = TScore(theta=-0.2, se=0.30)
    post = TScore(theta= 0.5, se=0.28)
    delta = ChangeScore(pre, post)
    delta.change           # T-score difference (post - pre)
    delta.se_change        # SE of the change (T-score metric)
    delta.rci              # Reliable Change Index
    delta.is_significant   # True if |RCI| > 1.96
    delta.change_ci        # (lower, upper) 95% CI of the change
    delta.classify_change()  # "improved", "stable", or "declined"
    delta.mcid_reached()     # True if |change| >= MCID
    delta.to_dict()          # JSON-safe dictionary

Notes:
    - `change` and `se_change` are in the T-score metric (SD = 10).
    - The SE of the change is computed as:
        se_change = 10 * sqrt(pre.se^2 + post.se^2)
      where pre.se and post.se are on the theta scale,
      and the factor of 10 converts to the T-score scale.
    - The provisional MCID is 5 T-score points.  This will be
      refined once anchor-based studies are completed.
"""

import numpy as np
from scipy.stats import norm

from .t_score import TScore


# ------------------------------------------------------------------
# Standalone helper functions
# ------------------------------------------------------------------

def mcid_reached(change, mcid=5.0):
    """
    Check whether the observed T-score change meets or exceeds the
    minimal clinically important difference.

    Parameters
    ----------
    change : float
        Observed T-score change (post - pre).
    mcid : float
        Minimal clinically important difference in T-score points.
        Default 5.0.

    Returns
    -------
    bool
        True if |change| >= mcid.
    """
    return abs(change) >= mcid


def classify_change(change, mcid=5.0):
    """
    Classify the direction and clinical significance of a change.

    Parameters
    ----------
    change : float
        Observed T-score change (post - pre).  Positive means
        higher physical function (improvement for SpineCAT).
    mcid : float
        Minimal clinically important difference.  Default 5.0.

    Returns
    -------
    str
        "improved" if change >= +mcid,
        "declined" if change <= -mcid,
        "stable"   otherwise.
    """
    if change >= mcid:
        return "improved"
    elif change <= -mcid:
        return "declined"
    else:
        return "stable"


# ------------------------------------------------------------------
# ChangeScore class
# ------------------------------------------------------------------

class ChangeScore:
    """
    Represents the difference between two SpineCAT administrations.

    Parameters
    ----------
    pre_score : TScore
        Score from the first (baseline) administration.
    post_score : TScore
        Score from the second (follow-up) administration.
    confidence : float
        Confidence level for the change CI (default 0.95).
    """

    def __init__(self, pre_score, post_score, confidence=0.95):
        if not isinstance(pre_score, TScore):
            raise TypeError("pre_score must be a TScore instance")
        if not isinstance(post_score, TScore):
            raise TypeError("post_score must be a TScore instance")

        self.pre_score = pre_score
        self.post_score = post_score
        self.confidence = float(confidence)

        # Change in T-score units
        self.change = self.post_score.t_score - self.pre_score.t_score

        # SE of the change in T-score units
        # SE(theta_change) = sqrt(se_pre^2 + se_post^2)   [theta scale]
        # SE(T_change)     = 10 * SE(theta_change)         [T-score scale]
        se_theta_change = np.sqrt(
            self.pre_score.se ** 2 + self.post_score.se ** 2
        )
        self.se_change = 10.0 * se_theta_change

        # Reliable Change Index (RCI)
        # RCI = change / se_change  (both in T-score metric)
        if self.se_change > 0:
            self.rci = self.change / self.se_change
        else:
            self.rci = float("inf") if self.change != 0 else 0.0

        # Statistical significance at the chosen confidence level
        z_crit = norm.ppf((1.0 + self.confidence) / 2.0)
        self.is_significant = abs(self.rci) > z_crit

        # Confidence interval for the change (T-score metric)
        margin = z_crit * self.se_change
        self.change_ci = (self.change - margin, self.change + margin)

    # ------------------------------------------------------------------
    # Convenience methods (mirror standalone helpers with instance data)
    # ------------------------------------------------------------------

    def mcid_reached(self, mcid=5.0):
        """True if |change| >= mcid (T-score points)."""
        return mcid_reached(self.change, mcid)

    def classify_change(self, mcid=5.0):
        """Return 'improved', 'stable', or 'declined'."""
        return classify_change(self.change, mcid)

    # ------------------------------------------------------------------
    # Serialization
    # ------------------------------------------------------------------

    def __repr__(self):
        cls = self.classify_change()
        sig = "*" if self.is_significant else ""
        return (
            f"ChangeScore(change={self.change:+.1f}{sig}, "
            f"RCI={self.rci:.2f}, "
            f"SE_change={self.se_change:.1f}, "
            f"class='{cls}')"
        )

    def to_dict(self):
        """Return a JSON-serializable dictionary of all change components."""
        return {
            "pre": self.pre_score.to_dict(),
            "post": self.post_score.to_dict(),
            "change": round(self.change, 1),
            "se_change": round(self.se_change, 2),
            "change_ci_lower": round(self.change_ci[0], 1),
            "change_ci_upper": round(self.change_ci[1], 1),
            "rci": round(self.rci, 3),
            "is_significant": self.is_significant,
            "mcid_reached": self.mcid_reached(),
            "classification": self.classify_change(),
            "confidence": self.confidence,
        }
