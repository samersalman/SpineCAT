#!/usr/bin/env python3
"""
Monte Carlo Simulation for SpineCAT Validation
===============================================

Simulates 1,000 respondents with known true theta values drawn from N(0,1),
runs each through a CATSession with probabilistically generated responses
using the GRM, and reports validation metrics.

Usage:
    python scripts/monte_carlo_validation.py
"""

import json
import os
import sys
from collections import Counter

import numpy as np

# Ensure project root is on the path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from cat_engine.grm import category_probabilities
from cat_engine.item_bank import ItemBank
from cat_engine.session import CATSession
from cat_engine.stopping import StoppingRule


def simulate_response(true_theta, item, rng):
    """
    Generate a probabilistic response for a given true theta and item.

    Uses the GRM to compute category probabilities, then samples
    a response category from that distribution.

    Parameters
    ----------
    true_theta : float
        The respondent's true latent trait value.
    item : dict
        Item dict with keys 'a' and 'thresholds'.
    rng : np.random.Generator
        Random number generator.

    Returns
    -------
    int
        Response on the 1-5 scale (user-facing).
    """
    a = item["a"]
    thresholds = item["thresholds"]
    probs = category_probabilities(true_theta, a, thresholds)
    # probs shape is (K+1,) for scalar theta — flatten to 1D
    probs = np.asarray(probs).flatten()
    # Ensure probabilities sum to 1 (numerical safety)
    probs = probs / probs.sum()
    # Sample a 0-indexed category
    category_0indexed = rng.choice(len(probs), p=probs)
    # Convert to 1-5 scale
    return int(category_0indexed) + 1


def run_simulation(n_respondents=1000, seed=42):
    """
    Run the Monte Carlo simulation.

    Parameters
    ----------
    n_respondents : int
        Number of simulated respondents.
    seed : int
        Random seed for reproducibility.

    Returns
    -------
    dict
        Dictionary with all simulation results.
    """
    rng = np.random.default_rng(seed)

    # Load item bank
    items_path = os.path.join(PROJECT_ROOT, "item_bank", "items_v1.json")
    bank = ItemBank(items_path)
    all_item_ids = [item["id"] for item in bank.get_all_items()]

    # Draw true thetas from N(0, 1)
    true_thetas = rng.standard_normal(n_respondents)

    # Storage
    results = []
    item_exposure_counter = Counter()

    for i, true_theta in enumerate(true_thetas):
        session = CATSession(bank)

        while True:
            item = session.get_next_item()
            if item is None:
                break

            # Simulate a response based on true theta
            response = simulate_response(true_theta, item, rng)
            result = session.record_response(item["id"], response)

            if result["is_complete"]:
                break

        # Get final results
        final = session.get_results()
        est_theta = final["theta"]
        se = final["se"]
        n_items = final["n_items"]
        items_used = [entry["item_id"] for entry in final["administered_items"]]

        # Track item exposure
        for item_id in items_used:
            item_exposure_counter[item_id] += 1

        results.append({
            "true_theta": float(true_theta),
            "est_theta": float(est_theta),
            "se": float(se),
            "n_items": n_items,
            "items_used": items_used,
        })

        if (i + 1) % 200 == 0:
            print(f"  Completed {i + 1}/{n_respondents} respondents...")

    return {
        "results": results,
        "item_exposure_counter": item_exposure_counter,
        "all_item_ids": all_item_ids,
        "n_respondents": n_respondents,
    }


def compute_and_print_metrics(sim_data):
    """Compute and print all validation metrics."""
    results = sim_data["results"]
    item_exposure_counter = sim_data["item_exposure_counter"]
    all_item_ids = sim_data["all_item_ids"]
    n_respondents = sim_data["n_respondents"]

    true_thetas = np.array([r["true_theta"] for r in results])
    est_thetas = np.array([r["est_theta"] for r in results])
    ses = np.array([r["se"] for r in results])
    n_items_arr = np.array([r["n_items"] for r in results])

    # -- Correlation --
    correlation = np.corrcoef(true_thetas, est_thetas)[0, 1]

    # -- Mean Absolute Error --
    mae = np.mean(np.abs(true_thetas - est_thetas))

    # -- Root Mean Square Error --
    rmse = np.sqrt(np.mean((true_thetas - est_thetas) ** 2))

    # -- Bias --
    bias = np.mean(est_thetas - true_thetas)

    # -- Test length --
    mean_length = np.mean(n_items_arr)
    median_length = np.median(n_items_arr)
    min_length = np.min(n_items_arr)
    max_length = np.max(n_items_arr)

    # -- SE statistics --
    mean_se = np.mean(ses)
    se_25 = np.percentile(ses, 25)
    se_50 = np.percentile(ses, 50)
    se_75 = np.percentile(ses, 75)

    # -- Item exposure --
    exposure_rates = {
        item_id: item_exposure_counter.get(item_id, 0) / n_respondents
        for item_id in all_item_ids
    }
    max_exposure = max(exposure_rates.values()) if exposure_rates else 0
    mean_exposure = np.mean(list(exposure_rates.values())) if exposure_rates else 0
    n_never_used = sum(1 for rate in exposure_rates.values() if rate == 0)

    # Top 10 most exposed items
    top_10 = sorted(exposure_rates.items(), key=lambda x: x[1], reverse=True)[:10]

    # -- Print report --
    print()
    print("=" * 65)
    print("  SpineCAT Monte Carlo Validation Results")
    print(f"  N = {n_respondents} respondents, true theta ~ N(0, 1)")
    print("=" * 65)
    print()

    print("  ACCURACY METRICS")
    print("  " + "-" * 50)
    print(f"    Correlation (true vs est theta):  {correlation:.4f}  (target: > 0.90)")
    print(f"    Mean Absolute Error (MAE):        {mae:.4f}")
    print(f"    Root Mean Square Error (RMSE):     {rmse:.4f}")
    print(f"    Bias (mean of est - true):         {bias:+.4f}")
    print()

    print("  TEST LENGTH")
    print("  " + "-" * 50)
    print(f"    Mean test length:    {mean_length:.2f}")
    print(f"    Median test length:  {median_length:.1f}   (target: 4-6 items)")
    print(f"    Min / Max:           {min_length} / {max_length}")
    print()

    print("  STANDARD ERROR (SE)")
    print("  " + "-" * 50)
    print(f"    Mean SE:             {mean_se:.4f}  (target: < 0.35)")
    print(f"    25th percentile:     {se_25:.4f}")
    print(f"    50th percentile:     {se_50:.4f}")
    print(f"    75th percentile:     {se_75:.4f}")
    print()

    print("  ITEM EXPOSURE")
    print("  " + "-" * 50)
    print(f"    Max exposure rate:   {max_exposure:.4f}  (target: < 0.40)")
    print(f"    Mean exposure rate:  {mean_exposure:.4f}")
    print(f"    Items never used:    {n_never_used} / {len(all_item_ids)}")
    print()
    print("    Top 10 most-exposed items:")
    for item_id, rate in top_10:
        print(f"      {item_id}:  {rate:.4f}  ({int(rate * n_respondents)} / {n_respondents})")
    print()

    # -- Summary assessment --
    print("  SUMMARY ASSESSMENT")
    print("  " + "-" * 50)
    checks = [
        ("Correlation > 0.90", correlation > 0.90),
        ("Mean SE < 0.35", mean_se < 0.35),
        ("Median test length 4-6", 4 <= median_length <= 6),
        ("Max exposure < 0.40", max_exposure < 0.40),
    ]
    for label, passed in checks:
        status = "PASS" if passed else "FAIL"
        print(f"    [{status}]  {label}")

    print()
    print("=" * 65)

    return {
        "correlation": correlation,
        "mae": mae,
        "rmse": rmse,
        "bias": bias,
        "mean_length": mean_length,
        "median_length": median_length,
        "mean_se": mean_se,
        "max_exposure": max_exposure,
    }


if __name__ == "__main__":
    print("Starting SpineCAT Monte Carlo validation...")
    sim_data = run_simulation(n_respondents=1000, seed=42)
    metrics = compute_and_print_metrics(sim_data)
