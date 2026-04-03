"""
item_bank.py — SpineCAT Item Bank loader.

Loads the item bank from a JSON file (e.g., item_bank/items_v1.json) and
provides accessor methods for the CAT engine.

IMPORTANT — Item format contract used by the CAT engine:

    {
        "id":         str,             # e.g. "SC001"
        "a":          float,           # GRM discrimination parameter
        "thresholds": [b1, b2, b3, b4] # GRM threshold parameters (ascending)
    }

    The CAT engine methods (select_next_item, score, etc.) expect items in
    this 3-key dict format.  The full item metadata (stem, subdomain, etc.)
    is available via get_item_full() but should NOT be passed into the CAT
    scoring/selection functions.

Usage:
    from cat_engine.item_bank import ItemBank

    bank = ItemBank("item_bank/items_v1.json")
    item = bank.get_item("SC001")          # CAT-engine format (id, a, thresholds)
    full = bank.get_item_full("SC001")     # full metadata dict
    all_items = bank.get_all_items()       # list of CAT-engine format dicts
    subs = bank.get_subdomains()           # list of subdomain names
"""

from __future__ import annotations

import json
import os
from typing import Any

# Schema validation is optional — uses jsonschema if installed, otherwise
# prints a warning and continues.
_HAS_JSONSCHEMA = False
try:
    import jsonschema  # type: ignore
    _HAS_JSONSCHEMA = True
except ImportError:
    pass


class ItemBank:
    """Loads and serves items from the SpineCAT item bank JSON file."""

    def __init__(self, filepath: str | None = None, validate: bool = True):
        """
        Parameters
        ----------
        filepath : str, optional
            Path to the item bank JSON file.  If None, tries the default
            location relative to the project root:
            ``<project_root>/item_bank/items_v1.json``
        validate : bool
            If True (default), validate the JSON against schema.json when
            jsonschema is available.
        """
        self._items_by_id: dict[str, dict[str, Any]] = {}
        self._items_list: list[dict[str, Any]] = []
        self._subdomains: list[str] = []
        self._raw: dict[str, Any] = {}

        if filepath is not None:
            self.load(filepath, validate=validate)

    # ── Loading ──────────────────────────────────────────────────────────

    def load(self, filepath: str, validate: bool = True) -> None:
        """Load item bank from a JSON file.

        Parameters
        ----------
        filepath : str
            Path to the JSON file (absolute or relative).
        validate : bool
            Validate against schema.json if jsonschema is available.
        """
        filepath = os.path.abspath(filepath)
        if not os.path.isfile(filepath):
            raise FileNotFoundError(f"Item bank file not found: {filepath}")

        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)

        # Optional schema validation
        if validate:
            self._validate_schema(data, filepath)

        self._raw = data
        self._subdomains = list(data.get("subdomains", []))
        self._items_by_id = {}
        self._items_list = []

        for item_data in data.get("items", []):
            self._items_by_id[item_data["id"]] = item_data
            self._items_list.append(item_data)

    def _validate_schema(self, data: dict, items_filepath: str) -> None:
        """Validate data against schema.json if jsonschema is installed."""
        if not _HAS_JSONSCHEMA:
            return  # silently skip — not a hard dependency

        schema_path = os.path.join(os.path.dirname(items_filepath), "schema.json")
        if not os.path.isfile(schema_path):
            return  # schema file not found, skip

        with open(schema_path, "r", encoding="utf-8") as f:
            schema = json.load(f)

        try:
            jsonschema.validate(instance=data, schema=schema)
        except jsonschema.ValidationError as exc:
            raise ValueError(
                f"Item bank validation failed: {exc.message}\n"
                f"  Path: {list(exc.absolute_path)}"
            ) from exc

    # ── Accessors (CAT-engine format) ────────────────────────────────────

    @staticmethod
    def _to_engine_format(item: dict[str, Any]) -> dict[str, Any]:
        """Convert a full item dict to the slim CAT-engine format.

        Returns
        -------
        dict with keys: id (str), a (float), thresholds (list[float])
        """
        return {
            "id": item["id"],
            "a": float(item["a"]),
            "thresholds": [float(b) for b in item["thresholds"]],
        }

    def get_item(self, item_id: str) -> dict[str, Any]:
        """Return a single item in **CAT-engine format** (id, a, thresholds).

        Raises KeyError if the item ID is not found.
        """
        if item_id not in self._items_by_id:
            raise KeyError(f"Item '{item_id}' not found in bank")
        return self._to_engine_format(self._items_by_id[item_id])

    def get_all_items(self) -> list[dict[str, Any]]:
        """Return all items in **CAT-engine format** (id, a, thresholds)."""
        return [self._to_engine_format(it) for it in self._items_list]

    def get_items_by_subdomain(self, subdomain: str) -> list[dict[str, Any]]:
        """Return items for a subdomain in **CAT-engine format**.

        Returns an empty list if the subdomain has no items (does not raise).
        """
        return [
            self._to_engine_format(it)
            for it in self._items_list
            if it.get("subdomain") == subdomain
        ]

    # ── Accessors (full metadata) ────────────────────────────────────────

    def get_item_full(self, item_id: str) -> dict[str, Any]:
        """Return the full item dict (all fields from JSON) for a given ID.

        Raises KeyError if the item ID is not found.
        """
        if item_id not in self._items_by_id:
            raise KeyError(f"Item '{item_id}' not found in bank")
        return dict(self._items_by_id[item_id])  # shallow copy

    def get_subdomains(self) -> list[str]:
        """Return the list of subdomain names."""
        return list(self._subdomains)

    # ── Utilities ────────────────────────────────────────────────────────

    def __len__(self) -> int:
        return len(self._items_list)

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items_by_id

    def __repr__(self) -> str:
        name = self._raw.get("bank_name", "unnamed")
        return f"<ItemBank '{name}' — {len(self)} items, {len(self._subdomains)} subdomains>"
