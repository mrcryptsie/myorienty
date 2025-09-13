import numpy as np
from typing import List, Dict
from sklearn.metrics import precision_score, recall_score, ndcg_score
import matplotlib.pyplot as plt
import seaborn as sns

class RecommendationMetrics:
    @staticmethod
    def calculate_precision_at_k(recommendations: List[Dict], relevant_items: List[int], k: int = 10) -> float:
        """Calcule la précision@k"""
        if not recommendations or k == 0:
            return 0.0
            
        top_k = [rec['filiere'].id for rec in recommendations[:k]]
        relevant_set = set(relevant_items)
        hits = sum(1 for item in top_k if item in relevant_set)
        return hits / k
    
    @staticmethod
    def calculate_recall_at_k(recommendations: List[Dict], relevant_items: List[int], k: int = 10) -> float:
        """Calcule le rappel@k"""
        if not recommendations or not relevant_items:
            return 0.0
            
        top_k = [rec['filiere'].id for rec in recommendations[:k]]
        relevant_set = set(relevant_items)
        hits = sum(1 for item in top_k if item in relevant_set)
        return hits / len(relevant_set) if relevant_set else 0.0
    
    @staticmethod
    def calculate_ndcg_at_k(recommendations: List[Dict], relevant_items: List[int], k: int = 10) -> float:
        """Calcule le NDCG@k"""
        if not recommendations or not relevant_items:
            return 0.0
            
        scores = [1.0 if rec['filiere'].id in relevant_items else 0.0 
                 for rec in recommendations[:k]]
        
        if not any(scores):  # Aucun item pertinent
            return 0.0
            
        ideal_scores = sorted(scores, reverse=True)
        return ndcg_score([scores], [ideal_scores])
    
    @staticmethod
    def calculate_map_at_k(recommendations: List[Dict], relevant_items: List[int], k: int = 10) -> float:
        """Calcule la MAP@k (Mean Average Precision)"""
        if not recommendations or not relevant_items:
            return 0.0
            
        top_k = [rec['filiere'].id for rec in recommendations[:k]]
        relevant_set = set(relevant_items)
        
        average_precision = 0.0
        num_hits = 0
        
        for i, item in enumerate(top_k):
            if item in relevant_set:
                num_hits += 1
                precision_at_i = num_hits / (i + 1)
                average_precision += precision_at_i
        
        return average_precision / min(len(relevant_set), k) if relevant_set else 0.0
    
    @staticmethod
    def calculate_diversity(recommendations: List[Dict], k: int = 10) -> float:
        """Calcule la diversité des recommandations"""
        if len(recommendations) < 2 or k < 2:
            return 0.0
            
        top_k = recommendations[:k]
        sectors = [rec['filiere'].secteur for rec in top_k if rec['filiere'].secteur]
        unique_sectors = len(set(sectors))
        return unique_sectors / k
    
    @staticmethod
    def calculate_novelty(recommendations: List[Dict], popular_filieres: set, k: int = 10) -> float:
        """Calcule la nouveauté (proportion de recommandations non populaires)"""
        if not recommendations:
            return 0.0
            
        top_k = recommendations[:k]
        novel_count = sum(1 for rec in top_k if rec['filiere'].id not in popular_filieres)
        return novel_count / k
    
    @staticmethod
    def generate_evaluation_report(recommendations: List[List[Dict]], 
                                 true_relevant_items: List[List[int]],
                                 k_values: List[int] = [5, 10, 20]) -> Dict:
        """Génère un rapport d'évaluation complet"""
        report = {}
        
        for k in k_values:
            report[f'k_{k}'] = {
                'precision': np.mean([
                    RecommendationMetrics.calculate_precision_at_k(recs, relevant, k)
                    for recs, relevant in zip(recommendations, true_relevant_items)
                ]),
                'recall': np.mean([
                    RecommendationMetrics.calculate_recall_at_k(recs, relevant, k)
                    for recs, relevant in zip(recommendations, true_relevant_items)
                ]),
                'ndcg': np.mean([
                    RecommendationMetrics.calculate_ndcg_at_k(recs, relevant, k)
                    for recs, relevant in zip(recommendations, true_relevant_items)
                ]),
                'map': np.mean([
                    RecommendationMetrics.calculate_map_at_k(recs, relevant, k)
                    for recs, relevant in zip(recommendations, true_relevant_items)
                ])
            }
        
        return report
    
    @staticmethod
    def plot_metrics_comparison(metrics_history: List[Dict], metric_name: str = 'precision'):
        """Trace l'évolution des métriques au cours du temps"""
        k_values = sorted([int(k.split('_')[1]) for k in metrics_history[0].keys()])
        
        plt.figure(figsize=(12, 6))
        
        for k in k_values:
            metric_values = [epoch[f'k_{k}'][metric_name] for epoch in metrics_history]
            plt.plot(metric_values, label=f'k={k}')
        
        plt.title(f'Évolution de la {metric_name} au cours des epochs')
        plt.xlabel('Epoch')
        plt.ylabel(metric_name.capitalize())
        plt.legend()
        plt.grid(True)
        plt.show()