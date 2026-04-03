#!/usr/bin/env python3
"""
run_cat.py — Interactive CLI runner for SpineCAT
=================================================

Administers the SpineCAT Computer Adaptive Test interactively in the
terminal.  Presents one item at a time, collects responses (1-5),
updates the theta estimate after each item, and stops when the
stopping rule is satisfied.

Usage:
    python run_cat.py
    python run_cat.py --content-balance
    python run_cat.py --items-file item_bank/items_v1.json --max-items 8
    python run_cat.py --se-threshold 0.25 --min-items 5

Results are saved to data/responses/session_YYYYMMDD_HHMMSS.json.
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import sys
from datetime import datetime

# Ensure imports work from the project root
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from cat_engine.item_bank import ItemBank
from cat_engine.session import CATSession
from cat_engine.stopping import StoppingRule


# ------------------------------------------------------------------
# CLI argument parsing
# ------------------------------------------------------------------

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="SpineCAT — Spine-specific Computer Adaptive Test",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Response scale:\n"
            "  1 = Unable to do\n"
            "  2 = With much difficulty\n"
            "  3 = With some difficulty\n"
            "  4 = With a little difficulty\n"
            "  5 = Without any difficulty\n"
        ),
    )
    parser.add_argument(
        "--items-file",
        default="item_bank/items_v1.json",
        help="Path to the item bank JSON file (default: item_bank/items_v1.json)",
    )
    parser.add_argument(
        "--content-balance",
        action="store_true",
        default=False,
        help="Enable subdomain content balancing during item selection",
    )
    parser.add_argument(
        "--min-items",
        type=int,
        default=4,
        help="Minimum items before the test can stop (default: 4)",
    )
    parser.add_argument(
        "--max-items",
        type=int,
        default=12,
        help="Maximum items to administer (default: 12)",
    )
    parser.add_argument(
        "--se-threshold",
        type=float,
        default=0.30,
        help="SE threshold for precision stopping (default: 0.30)",
    )
    return parser.parse_args()


# ------------------------------------------------------------------
# Display helpers
# ------------------------------------------------------------------

def print_header():
    """Print a welcome banner."""
    print()
    print("=" * 60)
    print("  SpineCAT — Spine Physical Function Assessment")
    print("=" * 60)
    print()
    print("You will be asked about your ability to perform various")
    print("physical activities.  For each question, respond with a")
    print("number from 1 to 5:")
    print()
    print("  1 = Unable to do")
    print("  2 = With much difficulty")
    print("  3 = With some difficulty")
    print("  4 = With a little difficulty")
    print("  5 = Without any difficulty")
    print()
    print("Press Ctrl+C at any time to stop early (partial results")
    print("will be saved).")
    print("-" * 60)
    print()


def print_item(item: dict, item_number: int):
    """Display a single item to the user."""
    print(f"  Question {item_number}:")
    print(f"  {item['stem']}")
    print()
    # Show response options in order 1-5
    options = item.get("response_options", {})
    for key in ["1", "2", "3", "4", "5"]:
        label = options.get(key, "")
        if label:
            print(f"    {key} — {label}")
    print()


def print_update(result: dict):
    """Show a brief estimate update after each response."""
    t = result["t_score"]
    se_t = result["se"] * 10  # convert theta SE to T-score SE for display
    print(f"  [Items: {result['n_items']}  |  "
          f"T-score: {t:.1f}  |  "
          f"SE(T): {se_t:.1f}]")
    print()


def print_final_report(results: dict):
    """Print the full final report."""
    print()
    print("=" * 60)
    print("  SpineCAT Results")
    print("=" * 60)
    print()
    print(f"  T-score:       {results['t_score']:.1f}")
    print(f"  95% CI:        [{results['ci_lower']:.1f}, {results['ci_upper']:.1f}]")
    print(f"  Reliability:   {results['reliability']:.3f}")
    print(f"  Items given:   {results['n_items']}")
    print(f"  Stop reason:   {results['stop_reason']}")
    print(f"  Theta (logit): {results['theta']:.4f}")
    print(f"  SE (theta):    {results['se']:.4f}")
    print()
    print("-" * 60)
    print("  Administered Items")
    print("-" * 60)
    for i, entry in enumerate(results["administered_items"], 1):
        resp = entry["response"]
        print(f"  {i:2d}. [{resp}] {entry['stem']}")
        print(f"       Subdomain: {entry['subdomain']}")
    print()
    print("=" * 60)


def get_response() -> int:
    """Prompt the user for a response (1-5). Loops until valid input."""
    while True:
        try:
            raw = input("  Your response (1-5): ").strip()
        except EOFError:
            # stdin closed — treat as interrupt
            raise KeyboardInterrupt
        if raw in ("1", "2", "3", "4", "5"):
            return int(raw)
        print("  ** Please enter a number from 1 to 5. **")
        print()


# ------------------------------------------------------------------
# Session saving
# ------------------------------------------------------------------

def save_session(results: dict, output_dir: str) -> str:
    """
    Save session results to a timestamped JSON file.

    Returns the file path written.
    """
    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"session_{timestamp}.json"
    filepath = os.path.join(output_dir, filename)

    payload = {
        "timestamp": datetime.now().isoformat(),
        **results,
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)

    return filepath


# ------------------------------------------------------------------
# Main CAT loop
# ------------------------------------------------------------------

def run_cat(args: argparse.Namespace):
    """Run the full interactive CAT session."""

    # Resolve items file path relative to project root
    items_path = args.items_file
    if not os.path.isabs(items_path):
        items_path = os.path.join(PROJECT_ROOT, items_path)

    # Load item bank
    try:
        bank = ItemBank(items_path)
    except FileNotFoundError:
        print(f"Error: Item bank file not found: {items_path}", file=sys.stderr)
        sys.exit(1)
    except (ValueError, json.JSONDecodeError) as e:
        print(f"Error loading item bank: {e}", file=sys.stderr)
        sys.exit(1)

    print(f"  Loaded {len(bank)} items from {os.path.basename(items_path)}")
    print()

    # Create stopping rule and session
    stopping_rule = StoppingRule(
        min_items=args.min_items,
        max_items=args.max_items,
        se_threshold=args.se_threshold,
    )
    session = CATSession(
        item_bank=bank,
        stopping_rule=stopping_rule,
        content_balance=args.content_balance,
    )

    # Output directory for saved results
    output_dir = os.path.join(PROJECT_ROOT, "data", "responses")

    # Flag for graceful Ctrl+C handling
    interrupted = False

    def handle_interrupt(signum, frame):
        nonlocal interrupted
        interrupted = True
        print("\n\n  ** Test interrupted — saving partial results... **")

    # Set up signal handler for SIGINT (Ctrl+C)
    original_handler = signal.getsignal(signal.SIGINT)
    signal.signal(signal.SIGINT, handle_interrupt)

    item_number = 0

    try:
        while not interrupted:
            item = session.get_next_item()
            if item is None:
                break

            item_number += 1
            print_item(item, item_number)

            try:
                response = get_response()
            except KeyboardInterrupt:
                interrupted = True
                print("\n\n  ** Test interrupted — saving partial results... **")
                break

            result = session.record_response(item["id"], response)
            print_update(result)

            if result["is_complete"]:
                break

    finally:
        # Restore original signal handler
        signal.signal(signal.SIGINT, original_handler)

    # Get results (final or partial)
    results = session.get_results()

    if interrupted and results["stop_reason"] is None:
        results["stop_reason"] = "user interrupted"

    # Display final report
    print_final_report(results)

    # Save to file
    try:
        filepath = save_session(results, output_dir)
        print(f"  Results saved to: {filepath}")
    except OSError as e:
        print(f"  Warning: Could not save results: {e}", file=sys.stderr)

    print()


# ------------------------------------------------------------------
# Entry point
# ------------------------------------------------------------------

def main():
    args = parse_args()
    print_header()
    run_cat(args)


if __name__ == "__main__":
    main()
