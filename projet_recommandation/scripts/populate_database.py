#!/usr/bin/env python3
"""
Script pour peupler la base de données avec des données d'exemple
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.database_init import init_database, get_session
from database.sql_models import *
from data.ingestion import DataIngestor
from data.preprocessing import DataPreprocessor
from database.chroma_setup import ChromaDBManager

def create_sample_data():
    """Crée des données d'exemple pour la base"""
    
    # Initialisation
    engine = init_database()
    session = get_session(engine)
    chroma_manager = ChromaDBManager()
    preprocessor = DataPreprocessor()
    ingestor = DataIngestor(session, chroma_manager, preprocessor)
    
    try:
        # Création des types d'université
        type_univs = [
            TypeUniv(nom="Université"),
            TypeUniv(nom="Grande École"),
            TypeUniv(nom="École de Commerce"),
            TypeUniv(nom="École d'Ingénieurs")
        ]
        session.add_all(type_univs)
        session.flush()
        
        # Création des diplômes
        diplomes = [
            Diplome(nom="Licence", duree_annees=3),
            Diplome(nom="Master", duree_annees=2),
            Diplome(nom="Doctorat", duree_annees=3),
            Diplome(nom="Diplôme d'Ingénieur", duree_annees=5)
        ]
        session.add_all(diplomes)
        session.flush()
        
        # Création des modes d'entrée
        modes_entree = [
            ModeEntree(nom="Concours"),
            ModeEntree(nom="Dossier"),
            ModeEntree(nom="Entretien"),
            ModeEntree(nom="PACES")
        ]
        session.add_all(modes_entree)
        session.flush()
        
        # Création des universités
        universites = [
            Universite(nom="Université Paris-Saclay", localisation="Paris", type_univ_id=1),
            Universite(nom="HEC Paris", localisation="Paris", type_univ_id=2),
            Universite(nom="Sorbonne Université", localisation="Paris", type_univ_id=1),
            Universite(nom="École Polytechnique", localisation="Palaiseau", type_univ_id=4)
        ]
        session.add_all(universites)
        session.flush()
        
        # Création des établissements
        etablissements = [
            Etablissement(nom="Faculté des Sciences", universite_id=1),
            Etablissement(nom="HEC Paris", universite_id=2),
            Etablissement(nom="Faculté de Médecine", universite_id=3),
            Etablissement(nom="École Polytechnique", universite_id=4)
        ]
        session.add_all(etablissements)
        session.flush()
        
        # Création des séries
        series = [
            Serie(nom="Série Scientifique"),
            Serie(nom="Série Littéraire"),
            Serie(nom="Série Économique"),
            Serie(nom="Série Technologique")
        ]
        session.add_all(series)
        session.flush()
        
        # Création des matières
        matieres = [
            Matiere(nom="Mathématiques"),
            Matiere(nom="Physique"),
            Matiere(nom="Chimie"),
            Matiere(nom="SVT"),
            Matiere(nom="Philosophie"),
            Matiere(nom="Littérature"),
            Matiere(nom="Histoire"),
            Matiere(nom="Géographie"),
            Matiere(nom="Anglais"),
            Matiere(nom="Économie")
        ]
        session.add_all(matieres)
        session.flush()
        
        # Création des coefficients par série
        # (Simplifié pour l'exemple)
        
        print("Données de base créées avec succès!")
        session.commit()
        
        # Exemple de création d'une filière
        filiere_data = {
            'nom': 'Génie Informatique',
            'description': 'Formation en ingénierie informatique spécialisée',
            'secteur': 'Technologie',
            'etablissement_id': 1,
            'universite_id': 1,
            'diplome_id': 4,
            'mode_entree_id': 1,
            'quota_bourses': 15,
            'quota_places': 120,
            'etat_marche': 'Innovant',
            'taux_emploi': 0.95,
            'salaire_moyen': 45000,
            'matieres_requises': [
                {'serie_id': 1, 'matiere_ids': [1, 2, 3]}  # Maths, Physique, Chimie
            ],
            'aspirations_cles': [
                {'aspiration': 'Intelligence artificielle'},
                {'aspiration': 'Développement logiciel'},
                {'aspiration': 'Innovation technologique'}
            ],
            'debouches': [
                {
                    'nom': 'Ingénieur Logiciel',
                    'description': 'Développement d applications',
                    'salaire_min': 40000,
                    'salaire_max': 70000
                }
            ]
        }
        
        filiere_id = ingestor.ingest_filiere(filiere_data)
        print(f"Filière créée avec ID: {filiere_id}")
        
    except Exception as e:
        session.rollback()
        print(f"Erreur: {e}")
        raise
    finally:
        session.close()

if __name__ == "__main__":
    create_sample_data()