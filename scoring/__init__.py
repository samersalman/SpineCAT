"""
scoring — T-score transformation and change detection for SpineCAT
==================================================================

Modules
-------
t_score       : Theta ↔ T-score conversion, confidence intervals, TScore class
change_score  : Pre/post comparison, MCID evaluation, ChangeScore class
"""

from .t_score import TScore, theta_to_tscore, tscore_to_theta, confidence_interval
from .change_score import ChangeScore, mcid_reached, classify_change

__all__ = [
    "TScore",
    "theta_to_tscore",
    "tscore_to_theta",
    "confidence_interval",
    "ChangeScore",
    "mcid_reached",
    "classify_change",
]
