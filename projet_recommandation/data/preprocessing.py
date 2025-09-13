import re
import numpy as np
from typing import List, Dict
from sentence_transformers import SentenceTransformer
from database.sql_models import Etudiant, Filiere

class DataPreprocessor:
    def __init__(self, model_name: str = 'paraphrase-multilingual-MiniLM-L12-v2'):
        self.model = SentenceTransformer(model_name)
        self.dimension = 384  # Dimension du modèle
    
    def clean_text(self, text: str) -> str:
        """Nettoie et normalise le texte"""
        if not text:
            return ""
        text = re.sub(r'[^\w\s]', ' ', text.lower())
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def generate_embedding(self, text: str) -> np.ndarray:
        """Génère un embedding pour un texte"""
        if not text:
            return np.zeros(self.dimension)
        return self.model.encode(text, show_progress_bar=False)
    
    def generate_student_embedding(self, student_data: Dict) -> np.ndarray:
        """Génère l'embedding complet d'un étudiant"""
        profile_text = self._create_student_profile_text(student_data)
        return self.generate_embedding(profile_text)
    
    def generate_filiere_embedding(self, filiere_data: Dict) -> np.ndarray:
        """Génère l'embedding complet d'une filière"""
        filiere_text = self._create_filiere_text(filiere_data)
        return self.generate_embedding(filiere_text)
    
    def _create_student_profile_text(self, student_data: Dict) -> str:
        """Crée le texte descriptif du profil étudiant"""
        notes_str = ", ".join([
            f"{matiere}: {note}" for matiere, note in student_data.get('notes_details', {}).items()
        ])
        
        aspirations_str = ". ".join(student_data.get('aspirations', []))
        
        return (f"Profil: {student_data.get('prenom', '')} {student_data.get('nom', '')}. "
                f"Série: {student_data.get('serie_nom', '')}. "
                f"Notes: {notes_str}. "
                f"Aspirations: {aspirations_str}")
    
    def _create_filiere_text(self, filiere_data: Dict) -> str:
        """Crée le texte descriptif d'une filière"""
        aspirations_str = " ".join(filiere_data.get('aspirations', []))
        debouches_str = " ".join([d.get('nom', '') for d in filiere_data.get('debouches', [])])
        
        return (f"Filière: {filiere_data.get('nom', '')}. "
                f"Description: {filiere_data.get('description', '')}. "
                f"Secteur: {filiere_data.get('secteur', '')}. "
                f"Aspirations: {aspirations_str}. "
                f"Débouchés: {debouches_str}")
    
    def prepare_training_data(self, students: List[Etudiant], filieres: List[Filiere]) -> Dict:
        """Prépare les données pour l'entraînement du RL"""
        training_data = {
            'states': [],
            'actions': [],
            'rewards': [],
            'next_states': [],
            'dones': []
        }
        
        for student in students:
            student_embedding = self.generate_student_embedding_from_db(student)
            
            for filiere in filieres:
                filiere_embedding = self.generate_filiere_embedding_from_db(filiere)
                
                # Création de l'état
                state = self._create_state_vector(student_embedding, filiere_embedding, student, filiere)
                training_data['states'].append(state)
                
                # Données simulées pour l'entraînement initial
                training_data['actions'].append(np.random.randint(0, 10))
                training_data['rewards'].append(np.random.uniform(0, 1))
                training_data['next_states'].append(state)  # Même état pour la démo
                training_data['dones'].append(False)
        
        return training_data
    
    def generate_student_embedding_from_db(self, student: Etudiant) -> np.ndarray:
        """Génère l'embedding d'un étudiant depuis la base de données"""
        notes_text = ", ".join([f"{rn.matiere.nom}: {rn.note}" for rn in student.releves_notes])
        aspirations_text = ". ".join([a.aspiration_texte for a in student.aspirations])
        
        profile_text = f"{student.prenom} {student.nom}. {student.serie.nom}. {notes_text}. {aspirations_text}"
        return self.generate_embedding(profile_text)
    
    def generate_filiere_embedding_from_db(self, filiere: Filiere) -> np.ndarray:
        """Génère l'embedding d'une filière depuis la base de données"""
        aspirations_text = " ".join([a.aspiration for a in filiere.aspirations_cles])
        debouches_text = " ".join([d.nom for d in filiere.debouches])
        
        filiere_text = f"{filiere.nom}. {filiere.description}. {filiere.secteur}. {aspirations_text}. {debouches_text}"
        return self.generate_embedding(filiere_text)
    
    def _create_state_vector(self, student_embedding: np.ndarray, 
                           filiere_embedding: np.ndarray, 
                           student: Etudiant, 
                           filiere: Filiere) -> np.ndarray:
        """Crée le vecteur d'état pour le RL"""
        # Features supplémentaires
        academic_fit = self._calculate_academic_fit(student, filiere)
        market_fit = self._calculate_market_fit(filiere)
        
        return np.concatenate([
            student_embedding,
            filiere_embedding,
            [academic_fit, market_fit, 0.5]  # Dernière valeur pour padding
        ])
    
    def _calculate_academic_fit(self, student: Etudiant, filiere: Filiere) -> float:
        """Calcule l'adéquation académique"""
        # Implémentation simplifiée
        return np.random.uniform(0.3, 0.9)
    
    def _calculate_market_fit(self, filiere: Filiere) -> float:
        """Calcule l'adéquation marché"""
        return filiere.taux_emploi or 0.5