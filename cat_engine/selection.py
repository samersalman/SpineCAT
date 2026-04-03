"""
Item Selection for SpineCAT — Maximum Fisher Information (MFI)
==============================================================

Selects the next item to administer in the adaptive test by choosing
the unadministered item that provides the most Fisher information at
the examinee's current theta estimate.

API summary (for session orchestrator):
    next_item = select_next_item(theta, available_items)
    next_item = select_next_item(theta, available_items,
                                  administered_ids={"SC001", "SC003"})
    next_item = select_next_item(theta, available_items,
                                  administered_ids=done,
                                  subdomain_counts=counts,
                                  content_balance=True)

    If all items have been administered, returns None.

Typical workflow inside the CAT loop:
    theta, se = eap_estimate(responses)
    next_item = select_next_item(theta, bank.get_all_items(),
                                  administered_ids=done_ids)
    if next_item is None:
        break   # item bank exhausted
"""

from __future__ import annotations

from typing import Any

from .information import item_information


def select_next_item(
    theta: float,
    available_items: list[dict[str, Any]],
    administered_ids: set[str] | None = None,
    subdomain_counts: dict[str, int] | None = None,
    content_balance: bool = False,
) -> dict[str, Any] | None:
    """
    Select the next item using Maximum Fisher Information (MFI).

    At the current theta estimate, compute Fisher information for every
    unadministered item and pick the one with the highest value.  When
    content balancing is enabled, ties (within 10 % of maximum) are
    broken in favour of items from under-represented subdomains.

    Parameters
    ----------
    theta : float
        Current theta estimate.  For the very first item (before any
        responses), pass 0.0 (the population mean under the standard
        normal prior).
    available_items : list[dict]
        Full item bank (or subset).  Each dict must contain at least:
            - ``'id'``         : str   — unique item identifier
            - ``'a'``          : float — discrimination parameter
            - ``'thresholds'`` : list[float] — threshold parameters
        For content balancing, items should also include:
            - ``'subdomain'``  : str   — subdomain label
    administered_ids : set[str] or None
        IDs of items already administered in this session.  These are
        excluded from selection.  Pass None or empty set if no items
        have been given yet.
    subdomain_counts : dict[str, int] or None
        Mapping from subdomain name to the number of items already
        administered from that subdomain.  Only used when
        ``content_balance=True``.
    content_balance : bool
        If True, apply content-balancing heuristic: among items whose
        information is within 10 % of the maximum, prefer items from
        the subdomain with the fewest administered items so far.
        Default False (pure MFI).

    Returns
    -------
    dict or None
        The selected item dict (same format as the input dicts), or
        None if every item in available_items has already been
        administered (item bank exhausted).

    Examples
    --------
    >>> items = [
    ...     {"id": "A", "a": 2.0, "thresholds": [-1, 0, 0.5, 1.5]},
    ...     {"id": "B", "a": 1.0, "thresholds": [-0.5, 0, 0.5, 1.0]},
    ... ]
    >>> select_next_item(0.0, items)["id"]
    'A'
    >>> select_next_item(0.0, items, administered_ids={"A"})["id"]
    'B'
    """
    if administered_ids is None:
        administered_ids = set()

    # ── Filter to unadministered items ──────────────────────────────
    candidates = [
        item for item in available_items
        if item["id"] not in administered_ids
    ]

    if not candidates:
        return None

    # ── Compute information for each candidate ──────────────────────
    info_values = [
        item_information(theta, item["a"], item["thresholds"])
        for item in candidates
    ]

    max_info = max(info_values)

    # ── Pure MFI (no content balancing) ─────────────────────────────
    if not content_balance or subdomain_counts is None:
        best_idx = info_values.index(max_info)
        return candidates[best_idx]

    # ── Content-balanced MFI ────────────────────────────────────────
    # Among items within 10 % of max information, prefer the one from
    # the subdomain with the fewest items administered so far.
    threshold = max_info * 0.90  # 10 % tolerance
    top_candidates = [
        (candidates[i], info_values[i])
        for i in range(len(candidates))
        if info_values[i] >= threshold
    ]

    # Sort top candidates: primary key = subdomain count (ascending),
    # secondary key = information (descending, to break further ties).
    def sort_key(pair):
        item, info = pair
        subdomain = item.get("subdomain", "")
        count = subdomain_counts.get(subdomain, 0)
        return (count, -info)

    top_candidates.sort(key=sort_key)
    return top_candidates[0][0]
