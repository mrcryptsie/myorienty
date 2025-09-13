import chromadb
from chromadb import PersistentClient
from datetime import datetime
import numpy as np
import json

class ChromaDBManager:
    def __init__(self, persist_directory: str = "./chroma_db"):
        self.client = PersistentClient(path=persist_directory)
        # Collections pour les embeddings
        self.student_embeddings = self.client.get_or_create_collection(name="student_embeddings")
        self.filiere_embeddings = self.client.get_or_create_collection(name="filiere_embeddings")
        self.feedback_data = self.client.get_or_create_collection(name="feedback_data")
    
    def store_student_embedding(self, student_id: int, embedding: list, metadata: dict):
        """Stocke l'embedding d'un étudiant"""
        self.student_embeddings.add(
            ids=[f"student_{student_id}"],
            embeddings=[embedding],
            metadatas=[metadata]
        )
    
    def store_filiere_embedding(self, filiere_id: int, embedding: list, metadata: dict):
        """Stocke l'embedding d'une filière"""
        self.filiere_embeddings.add(
            ids=[f"filiere_{filiere_id}"],
            embeddings=[embedding],
            metadatas=[metadata]
        )
    
    def get_similar_filieres(self, query_embedding: list, n_results: int = 10):
        """Trouve des filières similaires"""
        return self.filiere_embeddings.query(
            query_embeddings=[query_embedding],
            n_results=n_results
        )
    
    def store_feedback(self, student_id: int, filiere_id: int, liked: bool, reward: float):
        """Stocke le feedback pour l'apprentissage par renforcement"""
        self.feedback_data.add(
            ids=[f"feedback_{student_id}_{filiere_id}"],
            metadatas={
                'student_id': student_id,
                'filiere_id': filiere_id,
                'liked': liked,
                'reward': reward,
                'timestamp': str(datetime.now())
            }
        )