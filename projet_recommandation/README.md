# Système de Recommandation de Filières

Un système complet de recommandation utilisant l'apprentissage par renforcement et des embeddings sémantiques.

## Architecture

- **Base de données**: PostgreSQL + ChromaDB (vecteurs)
- **Embeddings**: SentenceTransformer (paraphrase-multilingual-MiniLM-L12-v2)
- **RL**: Deep Q-Learning avec PyTorch
- **Métriques**: Precision@K, Recall@K, NDCG, MAP, Diversité

## Installation

1. Cloner le projet
2. Installer les dépendances: `pip install -r requirements.txt`
3. Configurer la base PostgreSQL dans `.env`
4. Initialiser la base: `python scripts/populate_database.py`
5. Lancer: `python main.py`

## Utilisation

1. **Entraînement**: Entraîne le modèle RL sur les données existantes
2. **Recommandations**: Génère des recommandations pour un étudiant
3. **Évaluation**: Évalue les performances du modèle

## Structure des données

Voir `database/sql_models.py` pour le schéma complet de la base de données.