# Transaction Matching and Reconciliation

Système complet de rapprochement de transactions bancaires entre deux flux distincts, avec un algorithme de scoring pour identifier les réconciliations partielles à reprendre manuellement.

## 🎯 Caractéristiques

- **Rapprochement multi-critères**: Date, heure, ID commerçant, numéro de carte
- **Scoring détaillé**: Score global + scores par critère
- **Tolérances configurables**: Date (jours) et heure (minutes)
- **API REST**: Flask pour l'intégration dans d'autres systèmes
- **Export de données**: JSON et CSV
- **Validation manuelle**: Interface pour valider les rapprochements partiels
- **Tests complets**: Couverture unitaire

## 📋 Prérequis

- Python 3.8+
- pip

## 🚀 Installation

```bash
# Cloner/naviguer vers le projet
cd transaction_matching

# Installer les dépendances
pip install -r requirements.txt
```

## 📖 Utilisation

### 1. Utilisation simple en Python

```python
from datetime import datetime
from transaction_matching.core.matcher import AlgorithmeRapprochement
from transaction_matching.core.models import Transaction

# Créer l'algorithme
algo = AlgorithmeRapprochement(
    tolerance_minutes=5,
    tolerance_date_jours=0,
    seuil_match_minimum=85.0
)

# Créer les transactions
flux1 = [
    Transaction(
        id="T001",
        date=datetime(2026, 2, 9),
        heure=datetime(2026, 2, 9, 14, 30),
        id_commercant="COM001",
        numero_carte="1234 5678 9012 3456",
        montant=150.00
    )
]

flux2 = [
    Transaction(
        id="T101",
        date=datetime(2026, 2, 9),
        heure=datetime(2026, 2, 9, 14, 32),
        id_commercant="COM001",
        numero_carte="1234 5678 9012 3456",
        montant=150.00
    )
]

# Rapprocher
matches, non_matches1, non_matches2, _ = algo.rapprocher_flux(flux1, flux2)

# Résultats
for match in matches:
    print(f"Score: {match.score_global:.2f}%")
    print(f"  Date: {match.details_score['score_date']:.2f}%")
    print(f"  Heure: {match.details_score['score_heure']:.2f}%")
    print(f"  Commerçant: {match.details_score['score_id_commercant']:.2f}%")
    print(f"  Carte: {match.details_score['score_numero_carte']:.2f}%")
```

### 2. Lancer l'API Flask

```bash
python -m transaction_matching.app.server
```

L'API sera disponible sur `http://localhost:5000`

#### Endpoints disponibles:

**GET** `/api/health`
- Vérifier que l'API est en ligne

**GET/POST** `/api/config`
- Récupérer ou mettre à jour la configuration de l'algorithme

**POST** `/api/rapprocher`
```json
{
  "flux1": [
    {
      "id": "T001",
      "date": "2026-02-09",
      "heure": "2026-02-09T14:30:00",
      "id_commercant": "COM001",
      "numero_carte": "1234 5678 9012 3456",
      "montant": 150.00
    }
  ],
  "flux2": [
    {
      "id": "T101",
      "date": "2026-02-09",
      "heure": "2026-02-09T14:32:00",
      "id_commercant": "COM001",
      "numero_carte": "1234 5678 9012 3456",
      "montant": 150.00
    }
  ]
}
```

**GET** `/api/exporter?format=json`
- Exporter les résultats (format: json ou csv)

### 3. Exécuter les tests

```bash
pytest tests/ -v
pytest tests/ --cov=transaction_matching  # Avec couverture
```

### 4. Exécuter l'exemple

```bash
python example.py
```

## 🔧 Configuration de l'algorithme

Les paramètres principaux:

| Paramètre | Défaut | Description |
|-----------|--------|-------------|
| `tolerance_minutes` | 5 | Écart maximal en minutes pour l'heure |
| `tolerance_date_jours` | 0 | Écart maximal en jours pour la date |
| `seuil_match_minimum` | 85.0 | Score minimum pour un match automatique (0-100) |
| `utiliser_montant` | False | Inclure le montant dans le scoring |
| `tolerance_montant_pourcentage` | 0.01 | Tolérance montant (1% par défaut) |

## 📊 Scoring

Le score global combine:

- **Date** (30%): Exacte = 100, progressif selon tolérance
- **Heure** (30%): Exacte = 100, progressif selon tolérance
- **ID Commerçant** (20%): Exacte = 100, 0 sinon
- **Numéro Carte** (20%): Exact = 100, partiel = 50-90, 0 sinon

Les poids sont configurables lors de l'appel à `calculer_score_correspondance()`.

## 📁 Structure du projet

```
transaction_matching/
├── core/
│   ├── models.py          # Modèles Transaction et MatchResult
│   └── matcher.py         # Algorithme de rapprochement
├── app/
│   └── server.py          # API Flask
├── tests/
│   └── test_matcher.py    # Tests unitaires
└── __init__.py
```

## 🔐 Sécurité

- Les numéros de carte ne sont comparés que sur les 4 premiers et 4 derniers chiffres
- Les données sont traitées en mémoire (ne pas traiter en production sans audit)

## 📈 Améliorations futures

- Support pour d'autres critères de matching (numéro de client, etc.)
- Interface web (Streamlit ou React)
- Stockage des résultats en base de données
- Historique des réconciliations
- Machine learning pour optimiser les poids
- Support multi-devise

## 📝 Licence

MIT

## 👥 Support

Pour des questions ou problèmes, consultez la documentation ou les exemples.
