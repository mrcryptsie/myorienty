from database.database_init import get_session
from database.sql_models import *
from database.chroma_setup import ChromaDBManager
from .preprocessing import DataPreprocessor
from typing import List, Dict
import numpy as np

class DataIngestor:
    def __init__(self, db_session, chroma_manager: ChromaDBManager, preprocessor: DataPreprocessor):
        self.session = db_session
        self.chroma = chroma_manager
        self.preprocessor = preprocessor
    
    def ingest_student(self, student_data: Dict) -> int:
        """Ingère un étudiant avec toutes ses données"""
        try:
            # Création de l'étudiant
            student = Etudiant(
                nom=student_data['nom'],
                prenom=student_data['prenom'],
                email=student_data.get('email'),
                serie_id=student_data['serie_id']
            )
            self.session.add(student)
            self.session.flush()  # Pour obtenir l'ID
            
            # Notes
            for note_data in student_data.get('releves_notes', []):
                note = ReleveNote(
                    etudiant_id=student.id,
                    matiere_id=note_data['matiere_id'],
                    note=note_data['note']
                )
                self.session.add(note)
            
            # Aspirations
            for asp_data in student_data.get('aspirations_textuelles', []):
                aspiration = AspirationTextuelle(
                    etudiant_id=student.id,
                    aspiration_texte=asp_data['aspiration_texte']
                )
                self.session.add(aspiration)
            
            # Préférences
            for pref_data in student_data.get('preferences_etudes', []):
                preference = PreferenceEtude(
                    etudiant_id=student.id,
                    type_preference=pref_data['type_preference'],
                    valeur=pref_data['valeur']
                )
                self.session.add(preference)
            
            self.session.commit()
            
            # Génération et stockage de l'embedding
            student_profile = self._prepare_student_profile(student)
            embedding = self.preprocessor.generate_student_embedding(student_profile)
            
            # Stockage dans ChromaDB
            self.chroma.store_student_embedding(
                student.id, 
                embedding.tolist(), 
                {'student_id': student.id}
            )
            
            return student.id
            
        except Exception as e:
            self.session.rollback()
            raise e
    
    def ingest_filiere(self, filiere_data: Dict) -> int:
        """Ingère une filière avec toutes ses données"""
        try:
            # Création de la filière
            filiere = Filiere(
                nom=filiere_data['nom'],
                description=filiere_data.get('description'),
                secteur=filiere_data.get('secteur'),
                etablissement_id=filiere_data.get('etablissement_id'),
                universite_id=filiere_data.get('universite_id'),
                diplome_id=filiere_data.get('diplome_id'),
                mode_entree_id=filiere_data.get('mode_entree_id'),
                quota_bourses=filiere_data.get('quota_bourses'),
                quota_places=filiere_data.get('quota_places'),
                etat_marche=filiere_data.get('etat_marche'),
                taux_emploi=filiere_data.get('taux_emploi'),
                salaire_moyen=filiere_data.get('salaire_moyen')
            )
            self.session.add(filiere)
            self.session.flush()
            
            # Matières requises
            for mat_req_data in filiere_data.get('matieres_requises', []):
                mat_req = FiliereMatiereRequise(
                    filiere_id=filiere.id,
                    serie_id=mat_req_data['serie_id'],
                    matiere_ids=mat_req_data['matiere_ids']
                )
                self.session.add(mat_req)
            
            # Aspirations clés
            for asp_data in filiere_data.get('aspirations_cles', []):
                aspiration = FiliereAspirationMotCle(
                    filiere_id=filiere.id,
                    aspiration=asp_data['aspiration']
                )
                self.session.add(aspiration)
            
            # Débouchés
            for debouche_data in filiere_data.get('debouches', []):
                debouche = Debouche(
                    filiere_id=filiere.id,
                    nom=debouche_data['nom'],
                    description=debouche_data.get('description'),
                    salaire_min=debouche_data.get('salaire_min'),
                    salaire_max=debouche_data.get('salaire_max')
                )
                self.session.add(debouche)
            
            self.session.commit()
            
            # Génération et stockage de l'embedding
            filiere_text = self._prepare_filiere_text(filiere_data)
            embedding = self.preprocessor.generate_embedding(filiere_text)
            
            # Stockage dans PostgreSQL et ChromaDB
            filiere.embedding = embedding.tolist()
            self.session.commit()
            
            self.chroma.store_filiere_embedding(
                filiere.id,
                embedding.tolist(),
                {'filiere_id': filiere.id, 'nom': filiere.nom}
            )
            
            return filiere.id
            
        except Exception as e:
            self.session.rollback()
            raise e
    
    def _prepare_student_profile(self, student: Etudiant) -> str:
        """Prépare le texte du profil étudiant pour l'embedding"""
        notes_text = ", ".join([f"{n.matiere.nom}: {n.note}" for n in student.releves_notes])
        aspirations_text = ". ".join([a.aspiration_texte for a in student.aspirations])
        
        return f"Étudiant: {student.prenom} {student.nom}. Série: {student.serie.nom}. " \
               f"Notes: {notes_text}. Aspirations: {aspirations_text}"
    
    def _prepare_filiere_text(self, filiere_data: Dict) -> str:
        """Prépare le texte de la filière pour l'embedding"""
        aspirations_text = " ".join([a['aspiration'] for a in filiere_data.get('aspirations_cles', [])])
        return f"{filiere_data['nom']} {filiere_data.get('description', '')} {aspirations_text}"