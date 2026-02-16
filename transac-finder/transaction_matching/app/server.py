"""Flask application and routes"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime
import json
import pandas as pd
from pathlib import Path

from transaction_matching.core.matcher import AlgorithmeRapprochement
from transaction_matching.core.models import Transaction, MatchResult


class ReconciliationApp:
    """Application Flask pour la réconciliation de transactions"""
    
    def __init__(self, debug=False):
        self.app = Flask(__name__)
        self.app.config['DEBUG'] = debug
        CORS(self.app)
        
        self.algo = AlgorithmeRapprochement()
        self.dernier_resultat = None
        self.dernieres_donnees = {'flux1': [], 'flux2': []}
        
        self._register_routes()
    
    def _register_routes(self):
        """Enregistre les routes"""
        
        @self.app.route('/')
        def index():
            return {'status': 'ok', 'message': 'Transaction Matching API'}
        
        @self.app.route('/api/health')
        def health():
            return {'status': 'healthy', 'timestamp': datetime.now().isoformat()}
        
        @self.app.route('/api/config', methods=['GET', 'POST'])
        def config():
            """Récupère ou met à jour la configuration"""
            if request.method == 'GET':
                return {
                    'tolerance_minutes': self.algo.tolerance_minutes,
                    'tolerance_date_jours': self.algo.tolerance_date_jours,
                    'seuil_match_minimum': self.algo.seuil_match_minimum,
                    'utiliser_montant': self.algo.utiliser_montant,
                    'tolerance_montant_pourcentage': self.algo.tolerance_montant_pourcentage,
                }
            
            elif request.method == 'POST':
                data = request.get_json()
                
                # Mise à jour des paramètres
                if 'tolerance_minutes' in data:
                    self.algo.tolerance_minutes = int(data['tolerance_minutes'])
                if 'tolerance_date_jours' in data:
                    self.algo.tolerance_date_jours = int(data['tolerance_date_jours'])
                if 'seuil_match_minimum' in data:
                    self.algo.seuil_match_minimum = float(data['seuil_match_minimum'])
                if 'utiliser_montant' in data:
                    self.algo.utiliser_montant = bool(data['utiliser_montant'])
                if 'tolerance_montant_pourcentage' in data:
                    self.algo.tolerance_montant_pourcentage = float(data['tolerance_montant_pourcentage'])
                
                return {'status': 'configuration mise à jour'}
        
        @self.app.route('/api/rapprocher', methods=['POST'])
        def rapprocher():
            """Rapproche deux flux de transactions"""
            try:
                data = request.get_json()
                
                if not data or 'flux1' not in data or 'flux2' not in data:
                    return {'error': 'flux1 et flux2 sont requis'}, 400
                
                # Parser les transactions
                flux1_data = data['flux1']
                flux2_data = data['flux2']
                
                flux1 = []
                for t in flux1_data:
                    trans = Transaction(
                        id=t['id'],
                        date=datetime.fromisoformat(t['date']),
                        heure=datetime.fromisoformat(t['heure']),
                        id_commercant=t['id_commercant'],
                        numero_carte=t['numero_carte'],
                        montant=t.get('montant'),
                        devise=t.get('devise', 'EUR'),
                        reference=t.get('reference'),
                        description=t.get('description'),
                        flux_source='flux1'
                    )
                    flux1.append(trans)
                
                flux2 = []
                for t in flux2_data:
                    trans = Transaction(
                        id=t['id'],
                        date=datetime.fromisoformat(t['date']),
                        heure=datetime.fromisoformat(t['heure']),
                        id_commercant=t['id_commercant'],
                        numero_carte=t['numero_carte'],
                        montant=t.get('montant'),
                        devise=t.get('devise', 'EUR'),
                        reference=t.get('reference'),
                        description=t.get('description'),
                        flux_source='flux2'
                    )
                    flux2.append(trans)
                
                # Rapprochement
                matches, non_matches1, non_matches2, _ = self.algo.rapprocher_flux(
                    flux1,
                    flux2,
                    retourner_tous_les_scores=True
                )
                
                # Stockage des résultats
                self.dernier_resultat = (matches, non_matches1, non_matches2)
                self.dernieres_donnees = {'flux1': flux1, 'flux2': flux2}
                
                # Génération du rapport
                rapport = self.algo.generer_rapport(matches, non_matches1, non_matches2)
                
                return {
                    'status': 'success',
                    'rapport': rapport
                }
            
            except Exception as e:
                return {'error': str(e)}, 500
        
        @self.app.route('/api/details/<int:match_idx>', methods=['GET'])
        def get_match_details(match_idx):
            """Récupère les détails d'un match spécifique"""
            if not self.dernier_resultat:
                return {'error': 'Aucun résultat disponible'}, 404
            
            matches, _, _ = self.dernier_resultat
            
            if match_idx >= len(matches) or match_idx < 0:
                return {'error': 'Index invalide'}, 400
            
            match = matches[match_idx]
            return match.to_dict()
        
        @self.app.route('/api/valider-match', methods=['POST'])
        def valider_match():
            """Valide manuellement un match"""
            try:
                data = request.get_json()
                match_idx = data.get('match_idx')
                validé = data.get('validé', True)
                notes = data.get('notes', '')
                
                if not self.dernier_resultat:
                    return {'error': 'Aucun résultat disponible'}, 404
                
                matches, _, _ = self.dernier_resultat
                
                if match_idx >= len(matches) or match_idx < 0:
                    return {'error': 'Index invalide'}, 400
                
                matches[match_idx].validé_manuellement = validé
                matches[match_idx].notes = notes
                
                return {'status': 'match validé', 'match_idx': match_idx}
            
            except Exception as e:
                return {'error': str(e)}, 500
        
        @self.app.route('/api/exporter', methods=['GET'])
        def exporter():
            """Exporte les résultats en format JSON ou CSV"""
            if not self.dernier_resultat:
                return {'error': 'Aucun résultat disponible'}, 404
            
            format_export = request.args.get('format', 'json').lower()
            matches, non_matches1, non_matches2 = self.dernier_resultat
            
            rapport = self.algo.generer_rapport(matches, non_matches1, non_matches2)
            
            if format_export == 'csv':
                # Exporter les matches en CSV
                matches_data = []
                for m in matches:
                    matches_data.append({
                        'id_flux1': m.transaction_flux1.id,
                        'id_flux2': m.transaction_flux2.id,
                        'score': m.score_global,
                        'score_date': m.details_score.get('score_date', 0),
                        'score_heure': m.details_score.get('score_heure', 0),
                        'score_id_commercant': m.details_score.get('score_id_commercant', 0),
                        'score_carte': m.details_score.get('score_numero_carte', 0),
                    })
                
                df = pd.DataFrame(matches_data)
                csv_str = df.to_csv(index=False)
                
                return {
                    'format': 'csv',
                    'data': csv_str
                }
            else:
                return {
                    'format': 'json',
                    'rapport': rapport
                }
    
    def run(self, host='0.0.0.0', port=5000, debug=False):
        """Lance l'application"""
        self.app.run(host=host, port=port, debug=debug)


def create_app(debug=False):
    """Factory function pour créer l'application"""
    return ReconciliationApp(debug=debug).app


if __name__ == '__main__':
    app = ReconciliationApp(debug=True)
    app.run(debug=True)
