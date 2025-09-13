from dotenv import load_dotenv; load_dotenv()
import csv
import json
import os
import re
from database.database_init import get_session, init_database
from database.sql_models import Etablissement, Filiere, Matiere, ModeEntree, Serie, SerieMatiere, TypeUniv, Universite, Debouche, Diplome, FiliereAspirationMotCle, FiliereMatiereRequise

def main():
    print("Seeding the database...")
    file_path = os.path.join(os.path.dirname(__file__), 'unidata.csv')
    engine = init_database()
    session = get_session(engine)
    try:
        with open(file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for line_num, row in enumerate(reader, start=1):
                # TypeUniv : toutes les universités sont publiques
                type_univ = session.query(TypeUniv).filter_by(nom='Publique').first()
                if not type_univ:
                    type_univ = TypeUniv(nom='Publique')
                    session.add(type_univ)
                    session.flush()
                # Normalisation stricte des noms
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
                    return name
                university_name = normalize_name(row['university'])
                etablissement_name = normalize_name(row['etablissement'])
                # Universite (get or create) + contrôle
                # Recherche et création avec nom normalisé
                universite = session.query(Universite).filter_by(nom=university_name, type_univ_id=type_univ.id).first()
                if not universite:
                    # Vérifie s'il existe un doublon (nom exact, type exact)
                    universite_doublon = session.query(Universite).filter_by(nom=university_name).first()
                    if universite_doublon:
                        universite = universite_doublon
                    else:
                        universite = Universite(nom=university_name, type_univ_id=type_univ.id)
                        try:
                            session.add(universite)
                            session.flush()
                        except Exception:
                            session.rollback()
                            universite = session.query(Universite).filter_by(nom=university_name, type_univ_id=type_univ.id).first()
                if not universite:
                    print(f"[ERREUR] Universite non trouvée ou créée: {row['university']} (normalisé: {university_name})")
                    continue
                etablissement = session.query(Etablissement).filter_by(nom=etablissement_name).first()
                if etablissement:
                    if etablissement.universite_id != universite.id:
                        print(f"[WARNING] Etablissement '{row['etablissement']}' (normalisé: {etablissement_name}) déjà existant mais rattaché à une autre université (ID: {etablissement.universite_id} au lieu de {universite.id}). Utilisation de l'existant.")
                else:
                    try:
                        etablissement = Etablissement(nom=etablissement_name, universite_id=universite.id)
                        session.add(etablissement)
                        session.flush()
                    except Exception as e:
                        session.rollback()
                        print(f"[ERREUR] Création de l'établissement échouée: {row['etablissement']} (normalisé: {etablissement_name}) | Université ID: {universite.id} | Exception: {e}")
                        etablissement = session.query(Etablissement).filter_by(nom=etablissement_name).first()
                if not etablissement:
                    print(f"[ERREUR] Etablissement non trouvé ou créé: {row['etablissement']} (normalisé: {etablissement_name}) | Université ID: {universite.id}")
                    continue
                # ModeEntree (get or create) + contrôle
                mode_entree = session.query(ModeEntree).filter_by(nom=row['entry_mode']).first()
                if not mode_entree:
                    mode_entree = ModeEntree(nom=row['entry_mode'])
                    try:
                        session.add(mode_entree)
                        session.flush()
                    except Exception:
                        session.rollback()
                        mode_entree = session.query(ModeEntree).filter_by(nom=row['entry_mode']).first()
                if not mode_entree:
                    print(f"[ERREUR] ModeEntree non trouvé ou créé: {row['entry_mode']}")
                    continue
                # Diplome (get or create) + contrôle
                diplome = session.query(Diplome).filter_by(nom=row['diplome']).first()
                if not diplome:
                    diplome = Diplome(nom=row['diplome'])
                    try:
                        session.add(diplome)
                        session.flush()
                    except Exception:
                        session.rollback()
                        diplome = session.query(Diplome).filter_by(nom=row['diplome']).first()
                if not diplome:
                    print(f"[ERREUR] Diplome non trouvé ou créé: {row['diplome']}")
                    continue
                # Filiere (get or create) + contrôle
                filiere = session.query(Filiere).filter_by(nom=row['filiere'], etablissement_id=etablissement.id, universite_id=universite.id).first()
                if not filiere:
                    filiere = Filiere(
                        nom=row['filiere'],
                        etablissement_id=etablissement.id,
                        universite_id=universite.id,
                        mode_entree_id=mode_entree.id,
                        quota_bourses=int(float(row['quota_bourse'])),
                        quota_places=int(float(row['quota_fpp'])),
                        etat_marche=row['etat_marche'],
                        taux_emploi=float(row['taux_emploi']),
                        secteur=row['secteur'],
                        salaire_moyen=float(row['salaire_moyen']),
                        description=row['filiere_description'],
                        diplome_id=diplome.id
                    )
                    try:
                        session.add(filiere)
                        session.flush()
                    except Exception:
                        session.rollback()
                        filiere = session.query(Filiere).filter_by(nom=row['filiere'], etablissement_id=etablissement.id, universite_id=universite.id).first()
                if not filiere:
                    print(f"[ERREUR] Filiere non trouvée ou créée: {row['filiere']}")
                    continue
                # Aspirations
                aspirations = [asp.strip() for asp in row['filiere_aspirations'].split(',') if asp.strip()]
                for aspiration in aspirations:
                    asp_obj = session.query(FiliereAspirationMotCle).filter_by(filiere_id=filiere.id, aspiration=aspiration).first()
                    if not asp_obj:
                        asp_obj = FiliereAspirationMotCle(filiere_id=filiere.id, aspiration=aspiration)
                        session.add(asp_obj)
                # Series et matières + liaison FiliereMatiereRequise
                series_names = [s.strip() for s in row['bac_rec'].split(',')]
                matieres_blocks = [block.strip() for block in row['subjects'].split('|')]
                for series_name, matieres_block in zip(series_names, matieres_blocks):
                    serie = session.query(Serie).filter_by(nom=series_name).first()
                    if not serie:
                        serie = Serie(nom=series_name)
                        session.add(serie)
                        session.flush()
                    matieres_names = [subjects.strip() for subjects in matieres_block.split(',') if subjects.strip()]
                    matiere_ids = []
                    for matiere_name in matieres_names:
                        matiere = session.query(Matiere).filter_by(nom=matiere_name).first()
                        if not matiere:
                            matiere = Matiere(nom=matiere_name)
                            session.add(matiere)
                            session.flush()
                        matiere_ids.append(matiere.id)
                    # Créer la liaison FiliereMatiereRequise
                    if matiere_ids:
                        fmr = session.query(FiliereMatiereRequise).filter_by(filiere_id=filiere.id, serie_id=serie.id).first()
                        if not fmr:
                            fmr = FiliereMatiereRequise(filiere_id=filiere.id, serie_id=serie.id, matiere_ids=matiere_ids)
                            session.add(fmr)
                # Debouche
                metier = row['metier']
                description = row['description']
                raw_info = row['information']
                try:
                    parsed_info = json.loads(raw_info.replace('""', '"'))
                except Exception:
                    parsed_info = {}
                debouche = session.query(Debouche).filter_by(nom=metier, filiere_id=filiere.id).first()
                if not debouche:
                    debouche = Debouche(nom=metier, description=description, filiere_id=filiere.id)
                    session.add(debouche)
                    session.flush()
                print(f"Line: {line_num} processed")
            session.commit()
        print('Successfully seeded data from CSV.')
    except Exception as e:
        print(f"Error reading CSV: {e}")