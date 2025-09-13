import numpy as np
from collections import deque
import random
from typing import List, Tuple, Dict
import torch

class RLTrainer:
    def __init__(self, agent, memory_size: int = 10000, batch_size: int = 64):
        self.agent = agent
        self.memory = deque(maxlen=memory_size)
        self.batch_size = batch_size
        self.gamma = 0.99
        
    def add_experience(self, state: np.ndarray, action: int, reward: float,
                      next_state: np.ndarray, done: bool):
        """Ajoute une expérience à la mémoire de replay"""
        self.memory.append((state, action, reward, next_state, done))
        
    def sample_batch(self) -> List[Tuple]:
        """Échantillonne un batch aléatoire de la mémoire"""
        if len(self.memory) < self.batch_size:
            return []
            
        return random.sample(self.memory, self.batch_size)
    
    def train_step(self) -> float:
        """Effectue une étape d'entraînement"""
        batch = self.sample_batch()
        if not batch:
            return 0.0
            
        return self.agent.train(batch, self.gamma)
    
    def get_memory_size(self) -> int:
        """Retourne la taille actuelle de la mémoire"""
        return len(self.memory)
    
    def clear_memory(self):
        """Vide la mémoire"""
        self.memory.clear()
    
    def update_epsilon(self, episode: int, max_episodes: int, 
                      start_epsilon: float = 1.0, end_epsilon: float = 0.1) -> float:
        """Met à jour la valeur d'epsilon pour l'exploration"""
        epsilon = start_epsilon - (start_epsilon - end_epsilon) * (episode / max_episodes)
        return max(end_epsilon, epsilon)