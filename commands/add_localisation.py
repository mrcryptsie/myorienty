from dotenv import load_dotenv; load_dotenv()
from database.database_init import get_session, init_database
from database.sql_models import Universite
import re

def main():
    universites_benin = [
        {
            "nom": "Université d'Abomey-Calavi",
            "nom_new": "Université d'Abomey-Calavi (UAC)",
            "localisation": "Abomey-Calavi"
        },
        {
            "nom": "Université de Parakou",
            "nom_new": "Université de Parakou (UP)",
            "localisation": "Parakou"
        },
        {
            "nom": "Université Nationale d'Agriculture",
            "nom_new": "Université Nationale d'Agriculture (UNA)",
            "localisation": "Porto-Novo"
        },
        {
            "nom": "Université Nationale des Sciences, Technologie, Ingénierie et Mathématiques",
            "nom_new": "Université Nationale des Sciences, Technologie, Ingénierie et Mathématiques (UNSTIM)",
            "localisation": "Abomey",
        }
    ]
    engine = init_database()
    session = get_session(engine)
    def normalize_name(name):
        name = name.strip().lower()
        name = re.sub(r"[éèêë]", "e", name)
        name = re.sub(r"[àâä]", "a", name)
        name = re.sub(r"[îï]", "i", name)
        name = re.sub(r"[ôö]", "o", name)
        name = re.sub(r"[ûü]", "u", name)
        name = re.sub(r"[ç]", "c", name)
        name = re.sub(r"[^a-z0-9()' ]", "", name)
        name = re.sub(r"\s+", " ", name)
        name = name.replace("  ", " ") # supprime les doubles espaces
        return name
    for university in universites_benin:
            univ_nom = normalize_name(university['nom'])
            localisation = university['localisation']
            universite = session.query(Universite).filter_by(nom=univ_nom).first()
            if universite:
                # Vérifie que le nom cible n'existe pas déjà
                nom_cible = university['nom_new']
                universite_exist = session.query(Universite).filter_by(nom=nom_cible).first()
                if universite_exist and universite_exist.id != universite.id:
                    print(f"[ERREUR] Le nom cible '{nom_cible}' existe déjà pour une autre université. Mise à jour ignorée.")
                else:
                    universite.nom = nom_cible
                    universite.localisation = localisation
                    session.commit()
                    print(f"Updated {universite.nom} with localisation {universite.localisation}")
            else:
                print(f"Universite with nom '{university['nom']}' not found (normalisé: {univ_nom})")
