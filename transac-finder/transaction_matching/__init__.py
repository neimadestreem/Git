"""Transaction Matching and Reconciliation System"""

__version__ = "1.0.0"
__author__ = "Transaction Matching Team"

from transaction_matching.core.matcher import AlgorithmeRapprochement
from transaction_matching.core.models import Transaction, MatchResult

__all__ = [
    "AlgorithmeRapprochement",
    "Transaction",
    "MatchResult",
]
