"""Data models for transactions and matching results"""

from dataclasses import dataclass, field, asdict
from typing import Optional, Dict, Any
from datetime import datetime
import json


@dataclass
class Transaction:
    """Représente une transaction bancaire"""
    id: str
    date: datetime
    heure: datetime
    id_commercant: str
    numero_carte: str
    montant: Optional[float] = None
    devise: Optional[str] = "EUR"
    reference: Optional[str] = None
    description: Optional[str] = None
    flux_source: Optional[str] = None  # Pour tracker la source (flux1, flux2, etc.)

    def to_dict(self) -> Dict[str, Any]:
        """Convertit en dictionnaire pour sérialisation"""
        data = asdict(self)
        data['date'] = self.date.isoformat()
        data['heure'] = self.heure.isoformat()
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Transaction':
        """Crée une Transaction depuis un dictionnaire"""
        data_copy = data.copy()
        
        # Convertir les strings ISO en datetime si nécessaire
        if isinstance(data_copy.get('date'), str):
            data_copy['date'] = datetime.fromisoformat(data_copy['date'])
        if isinstance(data_copy.get('heure'), str):
            data_copy['heure'] = datetime.fromisoformat(data_copy['heure'])
        
        return cls(**data_copy)


@dataclass
class MatchResult:
    """Résultat du rapprochement entre deux transactions"""
    transaction_flux1: Transaction
    transaction_flux2: Transaction
    score_global: float  # 0 à 100
    details_score: Dict[str, float] = field(default_factory=dict)
    matched: bool = False
    validé_manuellement: Optional[bool] = None
    notes: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convertit en dictionnaire pour sérialisation"""
        return {
            'transaction_flux1': self.transaction_flux1.to_dict(),
            'transaction_flux2': self.transaction_flux2.to_dict(),
            'score_global': round(self.score_global, 2),
            'details_score': {k: round(v, 2) for k, v in self.details_score.items()},
            'matched': self.matched,
            'validé_manuellement': self.validé_manuellement,
            'notes': self.notes
        }

    def to_json(self) -> str:
        """Convertit en JSON"""
        return json.dumps(self.to_dict(), default=str)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MatchResult':
        """Crée un MatchResult depuis un dictionnaire"""
        data_copy = data.copy()
        data_copy['transaction_flux1'] = Transaction.from_dict(data_copy['transaction_flux1'])
        data_copy['transaction_flux2'] = Transaction.from_dict(data_copy['transaction_flux2'])
        return cls(**data_copy)
