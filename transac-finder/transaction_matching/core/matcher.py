"""Algorithme principal de rapprochement de transactions"""

from typing import List, Tuple, Dict, Optional
from datetime import datetime
from difflib import SequenceMatcher
from transaction_matching.core.models import Transaction, MatchResult


class AlgorithmeRapprochement:
    """
    Algorithme de rapprochement de deux flux de transactions
    basé sur critères métiers avec scoring de similarité.
    """

    def __init__(
        self,
        tolerance_minutes: int = 5,
        tolerance_date_jours: int = 0,
        seuil_match_minimum: float = 85.0,
        utiliser_montant: bool = False,
        tolerance_montant_pourcentage: float = 0.01  # 1%
    ):
        """
        Initialise l'algorithme de rapprochement.
        
        Args:
            tolerance_minutes: Tolérance en minutes pour la comparaison d'heure
            tolerance_date_jours: Tolérance en jours pour la comparaison de date
            seuil_match_minimum: Score minimum pour considérer un match (0-100)
            utiliser_montant: Si True, compare aussi les montants
            tolerance_montant_pourcentage: Tolérance sur le montant (pourcentage)
        """
        self.tolerance_minutes = tolerance_minutes
        self.tolerance_date_jours = tolerance_date_jours
        self.seuil_match_minimum = seuil_match_minimum
        self.utiliser_montant = utiliser_montant
        self.tolerance_montant_pourcentage = tolerance_montant_pourcentage

    def calculer_score_date(self, date1: datetime, date2: datetime) -> float:
        """
        Calcule le score de correspondance pour les dates (0-100).
        
        - 100: Date exacte
        - Réduction progressive pour les dates proches
        - 0: Au-delà de la tolérance
        """
        diff_days = abs((date1.date() - date2.date()).days)
        
        if diff_days == 0:
            return 100.0
        elif diff_days <= self.tolerance_date_jours:
            # Réduction progressive
            return max(0, 100 - (diff_days * 25))
        else:
            return 0.0

    def calculer_score_heure(self, heure1: datetime, heure2: datetime) -> float:
        """
        Calcule le score de correspondance pour les heures (0-100).
        
        - 100: Heure exacte
        - Réduction linéaire dans la tolérance
        - 0: Au-delà de la tolérance
        """
        diff_minutes = abs((heure1 - heure2).total_seconds() / 60)
        
        if diff_minutes == 0:
            return 100.0
        elif diff_minutes <= self.tolerance_minutes:
            # Réduction linéaire
            return 100 - (diff_minutes / self.tolerance_minutes * 20)
        else:
            return 0.0

    def calculer_score_id_commercant(self, id1: str, id2: str) -> float:
        """
        Calcule le score de correspondance pour l'ID commerçant.
        
        - 100: Exacte correspondance
        - 90+: Très haute similarité textuelle
        - 0: Pas de correspondance
        """
        if id1.strip() == id2.strip():
            return 100.0
        
        # Similarité textuelle pour variations mineures
        ratio = SequenceMatcher(None, id1.strip(), id2.strip()).ratio()
        return ratio * 100 if ratio > 0.85 else 0.0

    def calculer_score_numero_carte(self, carte1: str, carte2: str) -> float:
        """
        Calcule le score de correspondance pour le numéro de carte.
        
        - 100: Exact
        - 90: Premiers et derniers 4 chiffres correspondent
        - 50: Seulement premiers ou derniers 4 chiffres correspondent
        - 0: Pas de correspondance
        
        Note: Masque le milieu pour des raisons de sécurité
        """
        # Normalisation (enlever espaces, tirets)
        carte1_norm = carte1.replace(" ", "").replace("-", "").strip()
        carte2_norm = carte2.replace(" ", "").replace("-", "").strip()
        
        if carte1_norm == carte2_norm:
            return 100.0
        
        # Pour la sécurité, comparer les 4 premiers et 4 derniers chiffres
        if len(carte1_norm) >= 8 and len(carte2_norm) >= 8:
            debut_match = carte1_norm[:4] == carte2_norm[:4]
            fin_match = carte1_norm[-4:] == carte2_norm[-4:]
            
            if debut_match and fin_match:
                return 90.0
            elif debut_match or fin_match:
                return 50.0
        
        return 0.0

    def calculer_score_montant(self, montant1: Optional[float], montant2: Optional[float]) -> float:
        """
        Calcule le score de correspondance pour les montants.
        
        - 100: Montants identiques
        - 50-100: Montants proches (dans la tolérance)
        - 0: Montants trop différents
        """
        if montant1 is None or montant2 is None:
            return 100.0  # Ne pas pénaliser si montant absent
        
        if montant1 == 0 and montant2 == 0:
            return 100.0
        
        if montant1 == 0 or montant2 == 0:
            return 0.0
        
        # Calcul de la différence en pourcentage
        diff = abs(montant1 - montant2) / max(abs(montant1), abs(montant2))
        
        if diff == 0:
            return 100.0
        elif diff <= self.tolerance_montant_pourcentage:
            # Score proportionnel à la différence
            return 100 - (diff / self.tolerance_montant_pourcentage * 30)
        else:
            return 0.0

    def calculer_score_correspondance(
        self,
        trans1: Transaction,
        trans2: Transaction,
        poids: Optional[Dict[str, float]] = None
    ) -> MatchResult:
        """
        Calcule le score global de correspondance entre deux transactions.
        
        Args:
            trans1: Première transaction
            trans2: Deuxième transaction
            poids: Dictionnaire des poids par critère (doit sommer à 1.0)
                   Par défaut: date=30%, heure=30%, id_commercant=20%, numero_carte=20%
        
        Returns:
            MatchResult avec scores détaillés et score global
        """
        if poids is None:
            poids = {
                'date': 0.30,
                'heure': 0.30,
                'id_commercant': 0.20,
                'numero_carte': 0.20
            }
            
            # Ajouter poids pour montant si utilisé
            if self.utiliser_montant:
                poids = {
                    'date': 0.25,
                    'heure': 0.25,
                    'id_commercant': 0.20,
                    'numero_carte': 0.20,
                    'montant': 0.10
                }
        
        # Calcul des scores individuels
        score_date = self.calculer_score_date(trans1.date, trans2.date)
        score_heure = self.calculer_score_heure(trans1.heure, trans2.heure)
        score_id_comm = self.calculer_score_id_commercant(
            trans1.id_commercant,
            trans2.id_commercant
        )
        score_carte = self.calculer_score_numero_carte(
            trans1.numero_carte,
            trans2.numero_carte
        )
        
        # Score global pondéré
        score_global = (
            score_date * poids['date'] +
            score_heure * poids['heure'] +
            score_id_comm * poids['id_commercant'] +
            score_carte * poids['numero_carte']
        )
        
        # Ajouter score montant si activé
        if self.utiliser_montant and 'montant' in poids:
            score_montant = self.calculer_score_montant(trans1.montant, trans2.montant)
            score_global += score_montant * poids['montant']
        
        details = {
            'score_date': score_date,
            'score_heure': score_heure,
            'score_id_commercant': score_id_comm,
            'score_numero_carte': score_carte,
        }
        
        if self.utiliser_montant:
            details['score_montant'] = self.calculer_score_montant(
                trans1.montant,
                trans2.montant
            )
        
        matched = score_global >= self.seuil_match_minimum
        
        return MatchResult(
            transaction_flux1=trans1,
            transaction_flux2=trans2,
            score_global=score_global,
            details_score=details,
            matched=matched
        )

    def rapprocher_flux(
        self,
        flux1: List[Transaction],
        flux2: List[Transaction],
        retourner_tous_les_scores: bool = False
    ) -> Tuple[List[MatchResult], List[Transaction], List[Transaction], Optional[List[MatchResult]]]:
        """
        Rapproche deux flux de transactions.
        
        Utilise un algorithme greedy: pour chaque transaction du flux1,
        cherche le meilleur match dans flux2 (au-dessus du seuil).
        
        Args:
            flux1: Premier flux de transactions
            flux2: Deuxième flux de transactions
            retourner_tous_les_scores: Si True, retourne aussi les scores de tous les appairements
        
        Returns:
            Tuple: (matches, non_matches_flux1, non_matches_flux2, [tous_les_scores])
        """
        matches = []
        used_flux2 = set()
        tous_les_scores = [] if retourner_tous_les_scores else None
        
        for trans1 in flux1:
            meilleur_match = None
            meilleur_score = 0
            meilleur_idx = -1
            
            for idx, trans2 in enumerate(flux2):
                if idx in used_flux2:
                    continue
                
                result = self.calculer_score_correspondance(trans1, trans2)
                
                if retourner_tous_les_scores:
                    tous_les_scores.append(result)
                
                # Garder le meilleur match
                if result.score_global > meilleur_score:
                    meilleur_score = result.score_global
                    meilleur_match = result
                    meilleur_idx = idx
            
            # Ajouter le match s'il existe et dépasse le seuil
            if meilleur_match and meilleur_match.score_global >= self.seuil_match_minimum:
                matches.append(meilleur_match)
                used_flux2.add(meilleur_idx)
        
        # Identifier les non-matchés
        non_matches_flux1 = [
            trans for trans in flux1
            if not any(m.transaction_flux1.id == trans.id for m in matches)
        ]
        non_matches_flux2 = [
            trans for idx, trans in enumerate(flux2)
            if idx not in used_flux2
        ]
        
        return matches, non_matches_flux1, non_matches_flux2, tous_les_scores

    def generer_rapport(
        self,
        matches: List[MatchResult],
        non_matches1: List[Transaction],
        non_matches2: List[Transaction]
    ) -> Dict:
        """
        Génère un rapport de réconciliation.
        
        Returns:
            Dictionnaire avec statistiques et résultats
        """
        total_flux1 = len(matches) + len(non_matches1)
        total_flux2 = len(matches) + len(non_matches2)
        
        score_moyen = sum(m.score_global for m in matches) / len(matches) if matches else 0
        score_min = min(m.score_global for m in matches) if matches else 0
        score_max = max(m.score_global for m in matches) if matches else 0
        
        return {
            'resume': {
                'total_flux1': total_flux1,
                'total_flux2': total_flux2,
                'transactions_appariees': len(matches),
                'transactions_non_appariees_flux1': len(non_matches1),
                'transactions_non_appariees_flux2': len(non_matches2),
                'taux_reconciliation_flux1': (len(matches) / total_flux1 * 100) if total_flux1 > 0 else 0,
                'taux_reconciliation_flux2': (len(matches) / total_flux2 * 100) if total_flux2 > 0 else 0,
            },
            'scores': {
                'moyen': round(score_moyen, 2),
                'minimum': round(score_min, 2),
                'maximum': round(score_max, 2),
            },
            'matches': [m.to_dict() for m in matches],
            'non_matches_flux1': [t.to_dict() for t in non_matches1],
            'non_matches_flux2': [t.to_dict() for t in non_matches2],
        }
