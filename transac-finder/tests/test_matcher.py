"""Tests unitaires pour l'algorithme de rapprochement"""

import pytest
from datetime import datetime, timedelta
from transaction_matching.core.matcher import AlgorithmeRapprochement
from transaction_matching.core.models import Transaction, MatchResult


class TestAlgorithmeRapprochement:
    """Tests pour l'algorithme de rapprochement"""
    
    @pytest.fixture
    def algo(self):
        """Crée une instance de l'algorithme"""
        return AlgorithmeRapprochement(
            tolerance_minutes=5,
            tolerance_date_jours=0,
            seuil_match_minimum=85.0
        )
    
    @pytest.fixture
    def transactions_test(self):
        """Crée des transactions de test"""
        trans1 = Transaction(
            id="T001",
            date=datetime(2026, 2, 9),
            heure=datetime(2026, 2, 9, 14, 30),
            id_commercant="COM001",
            numero_carte="1234 5678 9012 3456",
            montant=150.00
        )
        
        trans2 = Transaction(
            id="T101",
            date=datetime(2026, 2, 9),
            heure=datetime(2026, 2, 9, 14, 32),
            id_commercant="COM001",
            numero_carte="1234 5678 9012 3456",
            montant=150.00
        )
        
        return trans1, trans2
    
    def test_score_date_exact(self, algo):
        """Test le score quand les dates sont identiques"""
        date = datetime(2026, 2, 9)
        score = algo.calculer_score_date(date, date)
        assert score == 100.0
    
    def test_score_date_differente(self, algo):
        """Test le score quand les dates sont différentes"""
        date1 = datetime(2026, 2, 9)
        date2 = datetime(2026, 2, 10)
        score = algo.calculer_score_date(date1, date2)
        assert score == 0.0
    
    def test_score_heure_exact(self, algo):
        """Test le score quand les heures sont identiques"""
        heure = datetime(2026, 2, 9, 14, 30)
        score = algo.calculer_score_heure(heure, heure)
        assert score == 100.0
    
    def test_score_heure_tolerance(self, algo):
        """Test le score avec heure dans la tolérance"""
        heure1 = datetime(2026, 2, 9, 14, 30)
        heure2 = datetime(2026, 2, 9, 14, 32)
        score = algo.calculer_score_heure(heure1, heure2)
        assert 75 < score < 100
    
    def test_score_heure_hors_tolerance(self, algo):
        """Test le score avec heure hors tolérance"""
        heure1 = datetime(2026, 2, 9, 14, 30)
        heure2 = datetime(2026, 2, 9, 14, 40)
        score = algo.calculer_score_heure(heure1, heure2)
        assert score == 0.0
    
    def test_score_id_commercant_exact(self, algo):
        """Test le score quand les IDs sont identiques"""
        score = algo.calculer_score_id_commercant("COM001", "COM001")
        assert score == 100.0
    
    def test_score_id_commercant_different(self, algo):
        """Test le score quand les IDs sont différents"""
        score = algo.calculer_score_id_commercant("COM001", "COM002")
        assert score == 0.0
    
    def test_score_numero_carte_exact(self, algo):
        """Test le score quand les numéros sont identiques"""
        score = algo.calculer_score_numero_carte(
            "1234 5678 9012 3456",
            "1234 5678 9012 3456"
        )
        assert score == 100.0
    
    def test_score_numero_carte_normalise(self, algo):
        """Test le score avec différents formats de numéro de carte"""
        score = algo.calculer_score_numero_carte(
            "1234-5678-9012-3456",
            "1234 5678 9012 3456"
        )
        assert score == 100.0
    
    def test_score_numero_carte_partiel(self, algo):
        """Test le score avec correspondance partielle de carte"""
        score = algo.calculer_score_numero_carte(
            "1234 5678 9999 3456",
            "1234 5678 8888 3456"
        )
        assert score == 90.0
    
    def test_score_montant_exact(self, algo):
        """Test le score quand les montants sont identiques"""
        score = algo.calculer_score_montant(100.0, 100.0)
        assert score == 100.0
    
    def test_score_montant_dans_tolerance(self, algo):
        """Test le score avec montant dans la tolérance"""
        score = algo.calculer_score_montant(100.0, 100.5)
        assert score > 70
    
    def test_score_montant_hors_tolerance(self, algo):
        """Test le score avec montant hors tolérance"""
        score = algo.calculer_score_montant(100.0, 120.0)
        assert score == 0.0
    
    def test_rapprochement_match_parfait(self, algo, transactions_test):
        """Test un rapprochement avec match parfait"""
        trans1, trans2 = transactions_test
        
        result = algo.calculer_score_correspondance(trans1, trans2)
        
        assert result.score_global >= 95
        assert result.matched is True
    
    def test_rapprochement_no_match(self, algo):
        """Test un rapprochement sans match"""
        trans1 = Transaction(
            id="T001",
            date=datetime(2026, 2, 9),
            heure=datetime(2026, 2, 9, 14, 30),
            id_commercant="COM001",
            numero_carte="1111 1111 1111 1111"
        )
        
        trans2 = Transaction(
            id="T101",
            date=datetime(2026, 2, 10),
            heure=datetime(2026, 2, 10, 14, 30),
            id_commercant="COM002",
            numero_carte="2222 2222 2222 2222"
        )
        
        result = algo.calculer_score_correspondance(trans1, trans2)
        
        assert result.matched is False
    
    def test_rapprochement_flux_complet(self, algo):
        """Test le rapprochement complet de deux flux"""
        flux1 = [
            Transaction(
                id="T001",
                date=datetime(2026, 2, 9),
                heure=datetime(2026, 2, 9, 14, 30),
                id_commercant="COM001",
                numero_carte="1234 5678 9012 3456"
            ),
            Transaction(
                id="T002",
                date=datetime(2026, 2, 9),
                heure=datetime(2026, 2, 9, 15, 45),
                id_commercant="COM002",
                numero_carte="9876 5432 1098 7654"
            ),
        ]
        
        flux2 = [
            Transaction(
                id="T101",
                date=datetime(2026, 2, 9),
                heure=datetime(2026, 2, 9, 14, 32),
                id_commercant="COM001",
                numero_carte="1234 5678 9012 3456"
            ),
            Transaction(
                id="T102",
                date=datetime(2026, 2, 9),
                heure=datetime(2026, 2, 9, 16, 00),
                id_commercant="COM002",
                numero_carte="9876 5432 1098 7654"
            ),
        ]
        
        matches, non_matches1, non_matches2, _ = algo.rapprocher_flux(flux1, flux2)
        
        assert len(matches) == 1  # Seulement le premier match
        assert len(non_matches1) == 1
        assert len(non_matches2) == 1


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
