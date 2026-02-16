"""Exemple d'utilisation de l'algorithme de rapprochement"""

from datetime import datetime
from transaction_matching.core.matcher import AlgorithmeRapprochement
from transaction_matching.core.models import Transaction
import json


def exemple_simple():
    """Exemple simple d'utilisation"""
    
    # Créer les transactions
    flux1 = [
        Transaction(
            id="T001",
            date=datetime(2026, 2, 9),
            heure=datetime(2026, 2, 9, 14, 30),
            id_commercant="COM001",
            numero_carte="1234 5678 9012 3456",
            montant=150.00
        ),
        Transaction(
            id="T002",
            date=datetime(2026, 2, 9),
            heure=datetime(2026, 2, 9, 15, 45),
            id_commercant="COM002",
            numero_carte="9876 5432 1098 7654",
            montant=75.50
        ),
    ]
    
    flux2 = [
        Transaction(
            id="T101",
            date=datetime(2026, 2, 9),
            heure=datetime(2026, 2, 9, 14, 32),  # 2 min de différence
            id_commercant="COM001",
            numero_carte="1234 5678 9012 3456",
            montant=150.00
        ),
        Transaction(
            id="T102",
            date=datetime(2026, 2, 9),
            heure=datetime(2026, 2, 9, 16, 00),  # 15 min de différence
            id_commercant="COM002",
            numero_carte="9876 5432 1098 7654",
            montant=75.50
        ),
    ]
    
    # Créer l'algorithme
    algo = AlgorithmeRapprochement(
        tolerance_minutes=5,
        seuil_match_minimum=85.0
    )
    
    # Rapprocher les flux
    matches, non_matches1, non_matches2, _ = algo.rapprocher_flux(flux1, flux2)
    
    # Afficher les résultats
    print("=== RÉSULTATS DU RAPPROCHEMENT ===\n")
    
    print(f"Transactions rapprochées: {len(matches)}")
    for match in matches:
        print(f"\n  {match.transaction_flux1.id} <-> {match.transaction_flux2.id}")
        print(f"  Score global: {match.score_global:.2f}%")
        print(f"    - Date: {match.details_score['score_date']:.2f}%")
        print(f"    - Heure: {match.details_score['score_heure']:.2f}%")
        print(f"    - ID Commerçant: {match.details_score['score_id_commercant']:.2f}%")
        print(f"    - Numéro Carte: {match.details_score['score_numero_carte']:.2f}%")
    
    print(f"\n\nTransactions non rapprochées (Flux1): {len(non_matches1)}")
    for trans in non_matches1:
        print(f"  {trans.id} - {trans.date} {trans.heure.time()}")
    
    print(f"\n\nTransactions non rapprochées (Flux2): {len(non_matches2)}")
    for trans in non_matches2:
        print(f"  {trans.id} - {trans.date} {trans.heure.time()}")
    
    # Générer un rapport
    rapport = algo.generer_rapport(matches, non_matches1, non_matches2)
    print("\n\n=== RAPPORT DE RÉCONCILIATION ===")
    print(json.dumps(rapport['resume'], indent=2, ensure_ascii=False))


def exemple_avec_configurations():
    """Exemple avec différentes configurations"""
    
    # Transactions test
    flux1 = [
        Transaction(
            id="T001",
            date=datetime(2026, 2, 9),
            heure=datetime(2026, 2, 9, 14, 30),
            id_commercant="COM001",
            numero_carte="1234 5678 9012 3456",
            montant=100.00
        ),
    ]
    
    flux2 = [
        Transaction(
            id="T101",
            date=datetime(2026, 2, 10),  # 1 jour de différence
            heure=datetime(2026, 2, 10, 14, 35),  # 5 min de différence
            id_commercant="COM001",
            numero_carte="1234 5678 9012 3456",
            montant=100.00
        ),
    ]
    
    # Configuration 1: Stricte (pas de tolérance de date)
    print("=== CONFIGURATION STRICTE ===")
    algo1 = AlgorithmeRapprochement(
        tolerance_minutes=5,
        tolerance_date_jours=0,
        seuil_match_minimum=85.0
    )
    
    result1 = algo1.calculer_score_correspondance(flux1[0], flux2[0])
    print(f"Score: {result1.score_global:.2f}% - Match: {result1.matched}\n")
    
    # Configuration 2: Flexible (tolérance de date)
    print("=== CONFIGURATION FLEXIBLE ===")
    algo2 = AlgorithmeRapprochement(
        tolerance_minutes=5,
        tolerance_date_jours=1,
        seuil_match_minimum=85.0
    )
    
    result2 = algo2.calculer_score_correspondance(flux1[0], flux2[0])
    print(f"Score: {result2.score_global:.2f}% - Match: {result2.matched}\n")
    
    # Configuration 3: Très stricte sur le score
    print("=== CONFIGURATION TRÈS STRICTE (95%) ===")
    algo3 = AlgorithmeRapprochement(
        tolerance_minutes=5,
        tolerance_date_jours=1,
        seuil_match_minimum=95.0
    )
    
    result3 = algo3.calculer_score_correspondance(flux1[0], flux2[0])
    print(f"Score: {result3.score_global:.2f}% - Match: {result3.matched}\n")


if __name__ == "__main__":
    exemple_simple()
    print("\n" + "="*60 + "\n")
    exemple_avec_configurations()
