"""
Stopping Rules for SpineCAT — Computer Adaptive Test Termination
================================================================

API summary (for session orchestrator):
    rule = StoppingRule(min_items=4, max_items=12, se_threshold=0.30)
    if rule.should_stop(n_administered, se, theta):
        reason = rule.get_reason()

Key design notes:
    - `se` is in the THETA metric (not T-score).
      An SE of 0.30 on the theta scale = 3.0 on the T-score scale,
      which corresponds to marginal reliability ≈ 0.91.
    - `theta` is accepted for future use (e.g., content-balancing rules)
      but is not currently used in stopping decisions.
    - `should_stop()` must be called before `get_reason()`.  Calling
      `get_reason()` without a prior call to `should_stop()` raises
      RuntimeError.

Typical workflow inside the CAT loop:
    theta, se = eap_estimate(responses)
    if stopping_rule.should_stop(len(responses), se, theta):
        break
"""


class StoppingRule:
    """
    Configurable stopping criteria for adaptive test administration.

    Parameters
    ----------
    min_items : int
        Minimum number of items that must be administered before the
        test can stop for precision.  Default 4.
    max_items : int
        Hard ceiling on the number of items.  The test always stops
        once this many items have been given.  Default 12.
    se_threshold : float
        Standard-error threshold on the theta scale.  When SE drops
        below this value (and min_items have been given), the test
        stops.  Default 0.30 (reliability ≈ 0.91).
    """

    def __init__(self, min_items=4, max_items=12, se_threshold=0.30):
        if min_items < 1:
            raise ValueError("min_items must be >= 1")
        if max_items < min_items:
            raise ValueError("max_items must be >= min_items")
        if se_threshold <= 0:
            raise ValueError("se_threshold must be > 0")

        self.min_items = min_items
        self.max_items = max_items
        self.se_threshold = se_threshold

        # Internal state — set by should_stop()
        self._reason = None
        self._stopped = False

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def should_stop(self, n_administered, se, theta=None):
        """
        Evaluate whether the test should stop.

        Parameters
        ----------
        n_administered : int
            Number of items administered so far.
        se : float
            Current standard error of the theta estimate (theta metric).
        theta : float or None
            Current theta estimate (reserved for future rules).

        Returns
        -------
        bool
            True if the test should stop.
        """
        # Case 1: haven't reached the minimum yet — keep going
        if n_administered < self.min_items:
            self._reason = "minimum not yet reached"
            self._stopped = False
            return False

        # Case 2: precision target met (and minimum satisfied)
        if se < self.se_threshold:
            self._reason = "precision reached"
            self._stopped = True
            return True

        # Case 3: hit the hard ceiling
        if n_administered >= self.max_items:
            self._reason = "maximum items reached"
            self._stopped = True
            return True

        # Otherwise, keep administering
        self._reason = "neither precision nor maximum reached"
        self._stopped = False
        return False

    def get_reason(self):
        """
        Return a human-readable string explaining the most recent
        stopping decision.

        Returns
        -------
        str
            One of:
            - "precision reached"
            - "maximum items reached"
            - "minimum not yet reached"
            - "neither precision nor maximum reached"

        Raises
        ------
        RuntimeError
            If should_stop() has not been called yet.
        """
        if self._reason is None:
            raise RuntimeError(
                "get_reason() called before should_stop(). "
                "Call should_stop() first."
            )
        return self._reason

    # ------------------------------------------------------------------
    # Convenience helpers
    # ------------------------------------------------------------------

    def __repr__(self):
        return (
            f"StoppingRule(min_items={self.min_items}, "
            f"max_items={self.max_items}, "
            f"se_threshold={self.se_threshold})"
        )

    def to_dict(self):
        """Return configuration as a plain dict (JSON-safe)."""
        return {
            "min_items": self.min_items,
            "max_items": self.max_items,
            "se_threshold": self.se_threshold,
        }
