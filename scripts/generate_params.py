#!/usr/bin/env python3
"""
generate_params.py — Generate simulated IRT parameters for the SpineCAT item bank.

Reads item_bank/items_v1.json, (re-)generates discrimination ('a') and threshold
parameters using truncated-normal sampling, and writes the updated file back.

Usage:
    python scripts/generate_params.py                      # default paths
    python scripts/generate_params.py --input path/to/items.json --output path/to/out.json
    python scripts/generate_params.py --seed 99            # override seed

Seed: 42 (default) for reproducibility.
"""

import argparse
import json
import os
import sys

import numpy as np


# ── Configuration ────────────────────────────────────────────────────────────

DEFAULT_SEED = 42

# Discrimination 'a' ranges per tier  (low, high)
A_RANGES = {
    "easy":      (2.0, 2.8),
    "moderate":  (2.5, 3.2),
    "hard":      (2.8, 3.8),
    "very_hard": (3.0, 4.2),
}

# Anchor thresholds per tier (b1, b2, b3, b4) – will be jittered ±0.2
ANCHOR_THRESHOLDS = {
    "easy":      [-3.0, -2.0, -1.0, 0.0],
    "moderate":  [-2.0, -1.0,  0.0, 1.0],
    "hard":      [-1.0,  0.0,  1.0, 2.0],
    "very_hard": [ 0.0,  1.0,  2.0, 3.0],
}

MIN_SPACING = 0.4  # minimum distance between consecutive thresholds


# ── Helpers ──────────────────────────────────────────────────────────────────

def truncated_normal(rng: np.random.Generator, low: float, high: float) -> float:
    """Sample from a normal distribution truncated to [low, high]."""
    mean = (low + high) / 2.0
    sd = (high - low) / 4.0  # ~95 % within range
    for _ in range(1000):
        val = rng.normal(mean, sd)
        if low <= val <= high:
            return round(float(val), 2)
    # Fallback: clamp
    return round(float(np.clip(rng.normal(mean, sd), low, high)), 2)


def generate_thresholds(rng: np.random.Generator, tier: str) -> list[float]:
    """Generate 4 ordered thresholds with jitter, enforcing minimum spacing."""
    anchors = ANCHOR_THRESHOLDS[tier]
    thresholds = []
    for anchor in anchors:
        jitter = rng.uniform(-0.2, 0.2)
        thresholds.append(round(anchor + jitter, 2))

    # Enforce ordering and minimum spacing
    for i in range(1, len(thresholds)):
        if thresholds[i] - thresholds[i - 1] < MIN_SPACING:
            thresholds[i] = round(thresholds[i - 1] + MIN_SPACING, 2)

    return thresholds


def generate_discrimination(rng: np.random.Generator, tier: str) -> float:
    """Sample a discrimination parameter for the given difficulty tier."""
    low, high = A_RANGES[tier]
    return truncated_normal(rng, low, high)


# ── Main ─────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Generate simulated GRM IRT parameters for SpineCAT items."
    )
    # Resolve paths relative to project root (parent of scripts/)
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    default_input = os.path.join(project_root, "item_bank", "items_v1.json")
    default_output = default_input  # overwrite in-place by default

    parser.add_argument("--input", "-i", default=default_input,
                        help="Path to items JSON file (default: item_bank/items_v1.json)")
    parser.add_argument("--output", "-o", default=default_output,
                        help="Path to write updated JSON (default: same as input)")
    parser.add_argument("--seed", "-s", type=int, default=DEFAULT_SEED,
                        help="Random seed (default: 42)")
    args = parser.parse_args()

    # Load item bank
    try:
        with open(args.input, "r", encoding="utf-8") as f:
            bank = json.load(f)
    except FileNotFoundError:
        print(f"Error: file not found — {args.input}", file=sys.stderr)
        sys.exit(1)
    except json.JSONDecodeError as exc:
        print(f"Error: invalid JSON — {exc}", file=sys.stderr)
        sys.exit(1)

    items = bank.get("items", [])
    if not items:
        print("Error: no items found in the bank.", file=sys.stderr)
        sys.exit(1)

    rng = np.random.default_rng(args.seed)

    # Generate parameters
    for item in items:
        tier = item.get("difficulty_tier", "moderate")
        if tier not in A_RANGES:
            print(f"Warning: unknown tier '{tier}' for {item['id']}, defaulting to moderate",
                  file=sys.stderr)
            tier = "moderate"

        item["a"] = generate_discrimination(rng, tier)
        item["thresholds"] = generate_thresholds(rng, tier)

    # Summary statistics
    a_vals = [it["a"] for it in items]
    print(f"Generated parameters for {len(items)} items (seed={args.seed})")
    print(f"  Discrimination (a): min={min(a_vals):.2f}  max={max(a_vals):.2f}  "
          f"mean={np.mean(a_vals):.2f}")
    for tier in ["easy", "moderate", "hard", "very_hard"]:
        count = sum(1 for it in items if it["difficulty_tier"] == tier)
        print(f"  {tier:>10s}: {count} items")

    # Validate threshold ordering & spacing
    violations = 0
    for item in items:
        t = item["thresholds"]
        for i in range(1, len(t)):
            if t[i] - t[i - 1] < MIN_SPACING - 0.001:  # floating tolerance
                violations += 1
                print(f"  ⚠ {item['id']}: spacing violation at b{i}→b{i+1} "
                      f"({t[i] - t[i-1]:.2f})", file=sys.stderr)
    if violations == 0:
        print("  Threshold ordering & spacing: OK ✓")

    # Write output
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(bank, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"Written to: {args.output}")


if __name__ == "__main__":
    main()
