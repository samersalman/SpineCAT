"""
CAT Session Orchestrator for SpineCAT
======================================

Stateful session that drives one adaptive test administration:
item selection, response recording, IRT scoring, and stopping.

Usage:
    from cat_engine.item_bank import ItemBank
    from cat_engine.session import CATSession

    bank = ItemBank("item_bank/items_v1.json")
    session = CATSession(bank)

    while True:
        item = session.get_next_item()
        if item is None:
            break
        # present item["stem"] to the user, collect response 1-5
        result = session.record_response(item["id"], response)
        if result["is_complete"]:
            break

    final = session.get_results()
"""

from __future__ import annotations

from typing import Any

from .scoring import eap_estimate
from .selection import select_next_item
from .stopping import StoppingRule
from .item_bank import ItemBank
from scoring.t_score import TScore


class CATSession:
    """Stateful CAT session that orchestrates item selection, scoring, and stopping."""

    def __init__(
        self,
        item_bank: ItemBank,
        stopping_rule: StoppingRule | None = None,
        content_balance: bool = False,
    ):
        """
        Parameters
        ----------
        item_bank : ItemBank
            An ItemBank instance (already loaded with items).
        stopping_rule : StoppingRule or None
            Stopping criteria.  Uses default StoppingRule() if None.
        content_balance : bool
            Whether to apply subdomain content balancing during
            item selection (default False — pure MFI).
        """
        self._bank = item_bank
        self._stopping_rule = stopping_rule or StoppingRule()
        self._content_balance = content_balance

        # Responses: list of (item_dict_slim, response_0indexed) tuples
        # for passing to eap_estimate().
        self._responses: list[tuple[dict[str, Any], int]] = []

        # Tracking
        self._administered_ids: set[str] = set()
        self._administered_items: list[dict[str, Any]] = []  # slim format
        self._response_log: list[dict[str, Any]] = []  # for results report
        self._subdomain_counts: dict[str, int] = {}

        # Current estimates
        self._theta: float = 0.0
        self._se: float = 1.0

        # Completion state
        self._is_complete: bool = False
        self._stop_reason: str | None = None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_next_item(self) -> dict[str, Any] | None:
        """
        Return the next item to administer, or None if the test is complete.

        The returned dict contains full item metadata (stem,
        response_options, subdomain, etc.) from ``get_item_full()``,
        suitable for display to the examinee.

        Returns
        -------
        dict or None
            Full item dict if more items should be given, None if the
            test should stop (already complete or stopping rule met).
        """
        # Already marked complete from a prior record_response call
        if self._is_complete:
            return None

        # Check stopping rule before selecting the next item.
        # This covers the case where the last record_response brought
        # the session to completion criteria but didn't set _is_complete
        # (shouldn't happen, but defensive).
        n = len(self._responses)
        if n > 0 and self._stopping_rule.should_stop(n, self._se, self._theta):
            self._is_complete = True
            self._stop_reason = self._stopping_rule.get_reason()
            return None

        # Select next item (slim format from the bank)
        all_items = self._bank.get_all_items()
        selected = select_next_item(
            theta=self._theta,
            available_items=all_items,
            administered_ids=self._administered_ids,
            subdomain_counts=self._subdomain_counts if self._content_balance else None,
            content_balance=self._content_balance,
        )

        if selected is None:
            # Item bank exhausted
            self._is_complete = True
            self._stop_reason = "item bank exhausted"
            return None

        # Return full item info for display
        return self._bank.get_item_full(selected["id"])

    def record_response(self, item_id: str, response: int) -> dict[str, Any]:
        """
        Record a response and update the theta estimate.

        Parameters
        ----------
        item_id : str
            The ID of the item that was administered.
        response : int
            The examinee's response on the 1-5 scale:
                1 = Unable to do
                2 = With much difficulty
                3 = With some difficulty
                4 = With a little difficulty
                5 = Without any difficulty

        Returns
        -------
        dict
            Current state with keys: theta, se, t_score, n_items,
            is_complete.
        """
        if self._is_complete:
            raise RuntimeError("Session is already complete; cannot record more responses.")

        if response < 1 or response > 5:
            raise ValueError(f"Response must be 1-5, got {response}")

        # Convert 1-5 (user scale) to 0-4 (IRT internal scale)
        response_irt = response - 1

        # Get slim item dict for IRT computations
        item_slim = self._bank.get_item(item_id)

        # Get full item for metadata (subdomain tracking)
        item_full = self._bank.get_item_full(item_id)

        # Record the response
        self._responses.append((item_slim, response_irt))
        self._administered_ids.add(item_id)
        self._administered_items.append(item_slim)

        # Track subdomain counts for content balancing
        subdomain = item_full.get("subdomain", "")
        self._subdomain_counts[subdomain] = self._subdomain_counts.get(subdomain, 0) + 1

        # Log for results report (user-facing scale)
        self._response_log.append({
            "item_id": item_id,
            "stem": item_full.get("stem", ""),
            "subdomain": subdomain,
            "response": response,
        })

        # Update theta estimate via EAP
        self._theta, self._se = eap_estimate(self._responses)

        # Check stopping rule
        n = len(self._responses)
        if self._stopping_rule.should_stop(n, self._se, self._theta):
            self._is_complete = True
            self._stop_reason = self._stopping_rule.get_reason()

        # Compute current T-score for display
        t = TScore(self._theta, self._se)

        return {
            "theta": self._theta,
            "se": self._se,
            "t_score": t.t_score,
            "n_items": n,
            "is_complete": self._is_complete,
        }

    def get_results(self) -> dict[str, Any]:
        """
        Final results after test completion.

        Returns
        -------
        dict
            Keys: theta, se, t_score, ci_lower, ci_upper, reliability,
            n_items, stop_reason, administered_items (list of dicts with
            item_id, stem, subdomain, response).
        """
        t = TScore(self._theta, self._se)
        return {
            "theta": round(self._theta, 4),
            "se": round(self._se, 4),
            "t_score": round(t.t_score, 1),
            "ci_lower": round(t.ci_lower, 1),
            "ci_upper": round(t.ci_upper, 1),
            "reliability": round(t.reliability, 4),
            "n_items": len(self._responses),
            "stop_reason": self._stop_reason,
            "administered_items": list(self._response_log),
        }

    def get_current_state(self) -> dict[str, Any]:
        """
        Current state for display during the test.

        Returns
        -------
        dict
            Keys: theta, se, t_score, n_items, is_complete.
        """
        t = TScore(self._theta, self._se)
        return {
            "theta": self._theta,
            "se": self._se,
            "t_score": t.t_score,
            "n_items": len(self._responses),
            "is_complete": self._is_complete,
        }
