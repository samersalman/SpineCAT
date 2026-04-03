"""
cat_engine — IRT / GRM engine for SpineCAT
===========================================

Core modules
------------
grm         : Samejima's Graded Response Model (boundary curves,
              category probabilities, log-likelihood)
scoring     : Expected A Posteriori (EAP) theta estimation
information : Fisher information for items and tests
selection   : Maximum Fisher Information item selection
item_bank   : Item bank loader
stopping    : Adaptive-test stopping rules
session     : Stateful CAT session orchestrator
"""

from .grm import boundary_curve, category_probabilities, log_likelihood
from .scoring import eap_estimate
from .information import item_information, test_information
from .selection import select_next_item
from .item_bank import ItemBank
from .stopping import StoppingRule
from .session import CATSession

__all__ = [
    "boundary_curve",
    "category_probabilities",
    "log_likelihood",
    "eap_estimate",
    "item_information",
    "test_information",
    "select_next_item",
    "ItemBank",
    "StoppingRule",
    "CATSession",
]
