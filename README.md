# Pipeline ETL: API vers Data Lake

## Structure du Projet

```
src/
├── config.py              # Configuration centralisée
├── main.py                # Point d'entrée
├── etl/
│   ├── extraction.py      # Extraction des données
│   ├── transformation.py  # Transformation des données
│   ├── loading.py         # Chargement des données
│   └── pipeline.py        # Orchestration
└── utils/
    ├── http_client.py     # Client HTTP avec retry
    └── logging.py         # Configuration du logging

data_lake/
├── raw/                   # Données brutes extraites
├── processed/             # Données traitées (future)
└── logs/                  # Fichiers logs
```

## Installation

```bash
pip install -r requirements.txt
```

## Utilisation

```bash
python -m src.main
```

ou

```bash
cd src && python main.py
```

## Architecture

### Modules

- **config.py**: Centralise toute la configuration (URLs, chemins, paramètres)
- **extraction.py**: Extraction paginée de l'API CoinGecko
- **transformation.py**: Normalisation JSON, typage des colonnes, nettoyage
- **loading.py**: Écriture en Parquet avec timestamp
- **pipeline.py**: Orchestration du flux ETL
- **http_client.py**: Session HTTP avec retry automatique
- **logging.py**: Configuration du logging console + fichier

### Avantages de cette structure

✅ **Séparation des responsabilités**: Chaque module a une fonction unique  
✅ **Maintenabilité**: Code facile à modifier et tester  
✅ **Réutilisabilité**: Les modules peuvent être importés indépendamment  
✅ **Configurabilité**: Configuration centralisée et facile  
✅ **Logging**: Logs console et fichier pour chaque module  

## Développement Futur

- [ ] Tests unitaires (`tests/`)
- [ ] Support des variables d'environnement (`.env`)
- [ ] Pipeline de données traitées
- [ ] Validations de schéma
- [ ] Scheduling avec Airflow/Prefect
