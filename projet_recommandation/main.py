#!/usr/bin/env python3
"""
Point d'entrée principal de l'application de recommandation
"""

import os
import numpy as np
from dotenv import load_dotenv
load_dotenv()
import sys
from database.database_init import init_database, get_session
from database.chroma_setup import ChromaDBManager
from data.preprocessing import DataPreprocessor
from models.embedding_model import EmbeddingModel
from models.reinforcement_learning import ReinforcementLearningAgent
from services.recommender_engine import RecommenderEngine
from training.rl_trainer import RLTrainer
from utils.metrics import RecommendationMetrics

def main():
    """Fonction principale"""
    print("Initialisation du système de recommandation...")
    
    # Initialisation des composants
    engine = init_database()
    session = get_session(engine)
    chroma_manager = ChromaDBManager()
    preprocessor = DataPreprocessor()
    embedding_model = EmbeddingModel()
    
    # Dimensions pour le RL
    state_dim = 384 * 2 + 4  # embeddings étudiant + filière + 4 features
    action_dim = 10  # 10 niveaux de recommandation
    
    # Agent RL
    rl_agent = ReinforcementLearningAgent(state_dim, action_dim)
    recommender = RecommenderEngine(embedding_model, rl_agent)
    trainer = RLTrainer(rl_agent)
    
    print("Système initialisé avec succès!")
    
    # Menu principal
    while True:
        print("\n=== SYSTÈME DE RECOMMANDATION ===")
        print("1. Entraîner le modèle")
        print("2. Faire des recommandations")
        print("3. Évaluer le modèle")
        print("4. Quitter")
        
        choice = input("Choix: ").strip()
        
        if choice == '1':
            train_model(session, recommender, trainer)
        elif choice == '2':
            make_recommendations(session, recommender)
        elif choice == '3':
            evaluate_model(session, recommender)
        elif choice == '4':
            print("Au revoir!")
            break
        else:
            print("Choix invalide!")

def train_model(session, recommender, trainer):
    """Entraîne le modèle de recommandation"""
    print("\n--- Entraînement du modèle ---")
    
    # Récupération des données
    from database.sql_models import Etudiant, Filiere
    students = session.query(Etudiant).limit(100).all()
    filieres = session.query(Filiere).all()
    
    if not students or not filieres:
        print("Données insuffisantes pour l'entraînement!")
        return
    
    print(f"Entraînement sur {len(students)} étudiants et {len(filieres)} filières...")
    
    # Entraînement
    for episode in range(100):
        epsilon = trainer.update_epsilon(episode, 100)
        
        for student in students:
            # Génération des recommandations
            recommendations = recommender.recommend_for_student(student, filieres, epsilon)
            
            # Simulation de feedback (à remplacer par de vrais feedbacks)
            for rec in recommendations:
                reward = simulate_feedback(student, rec['filiere'])
                trainer.add_experience(
                    rec['state'],
                    rec['action'],
                    reward,
                    rec['state'],  # next_state (simplifié)
                    False
                )
        
        # Entraînement sur le batch
        loss = trainer.train_step()
        
        if episode % 10 == 0:
            print(f"Epoch {episode}: Loss = {loss:.4f}, Epsilon = {epsilon:.3f}")
            trainer.agent.update_target_network()
    
    print("Entraînement terminé!")

def make_recommendations(session, recommender):
    """Fait des recommandations pour un étudiant"""
    print("\n--- Génération de recommandations ---")
    student = recommender.get_or_create_student()
    if not student:
        print("Étudiant non trouvé ou création échouée!")
        return
    from database.sql_models import Filiere, FiliereMatiereRequise
    serie_id = student.serie_id
    accessible_filiere_ids = set()
    for fmr in session.query(FiliereMatiereRequise).filter_by(serie_id=serie_id).all():
        accessible_filiere_ids.add(fmr.filiere_id)
    filieres = session.query(Filiere).filter(Filiere.id.in_(accessible_filiere_ids)).all()
    print(f"Nombre de filières accessibles pour la série {serie_id} : {len(filieres)}")
    recommendations = recommender.recommend_for_student(student, filieres, epsilon=0.1)
    print(f"Nombre de recommandations générées : {len(recommendations)}")
    print(f"\nRecommandations pour {student.prenom} {student.nom} (ID: {student.id}):")
    print("-" * 50)
    for i, rec in enumerate(recommendations[:10], 1):
        print(f"{i}. {rec['filiere_nom']} - Score: {rec['score']:.3f}")

def evaluate_model(session, recommender):
    """Évalue les performances du modèle"""
    print("\n--- Évaluation du modèle ---")
    
    from database.sql_models import Etudiant, Filiere
    students = session.query(Etudiant).limit(20).all()
    filieres = session.query(Filiere).all()
    
    if not students:
        print("Aucun étudiant pour l'évaluation!")
        return
    
    all_recommendations = []
    
    for student in students:
        recommendations = recommender.recommend_for_student(student, filieres)
        all_recommendations.append(recommendations)
    
    # Simulation d'items pertinents (à remplacer par de vrais données)
    true_relevant = []
    for student in students:
        # Simulation: 3 filières aléatoires comme pertinentes
        relevant_ids = [f.id for f in np.random.choice(filieres, 3, replace=False)]
        true_relevant.append(relevant_ids)
    
    # Calcul des métriques
    metrics = RecommendationMetrics()
    report = metrics.generate_evaluation_report(all_recommendations, true_relevant)
    
    print("\nRapport d'évaluation:")
    print("-" * 30)
    for k, scores in report.items():
        print(f"{k}:")
        for metric, value in scores.items():
            print(f"  {metric}: {value:.3f}")

def simulate_feedback(student, filiere):
    """Simule le feedback utilisateur"""
    # Logique de simulation simple
    return np.random.uniform(0.7, 1.0)  # Feedback généralement positif

if __name__ == "__main__":
    main()