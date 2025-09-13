from dotenv import load_dotenv; load_dotenv()
import csv
import os
from database.database_init import get_session, init_database
from database.sql_models import Serie, Matiere, SerieMatiere

def main():
    print("Seeding coef...")
    file_path = os.path.join(os.path.dirname(__file__), 'seedcoef.csv')
    engine = init_database()
    session = get_session(engine)
    try:
        with open(file_path, newline='', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                serie_name = row['serie']
                matiere_name = row['matiere']
                coef_value = float(row['coef'])
                # Fetch or create Serie
                serie = session.query(Serie).filter_by(nom=serie_name).first()
                if not serie:
                    serie = Serie(nom=serie_name)
                    session.add(serie)
                    session.flush()
                # Fetch or create Matiere
                matiere = session.query(Matiere).filter_by(nom=matiere_name).first()
                if not matiere:
                    matiere = Matiere(nom=matiere_name)
                    session.add(matiere)
                    session.flush()
                # Create or update SerieMatiere
                seriematiere = session.query(SerieMatiere).filter_by(serie_id=serie.id, matiere_id=matiere.id).first()
                if not seriematiere:
                    seriematiere = SerieMatiere(serie_id=serie.id, matiere_id=matiere.id, coefficient=coef_value)
                    session.add(seriematiere)
                else:
                    seriematiere.coefficient = coef_value
            session.commit()
        print("Coefficients seeded successfully!")
    except FileNotFoundError:
        print(f"File not found: {file_path}")
            
