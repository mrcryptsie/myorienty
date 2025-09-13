from dotenv import load_dotenv; load_dotenv()
from database.database_init import get_session, init_database
from database.sql_models import Diplome

def main():
    print("Seeding diplomes...")
    diplomes = [
        (1, 'Licence', 3),
        (2, 'Master', 2),
        (3, 'BTS', 2),
        (4, 'Doctorat', 3),
        (5, 'Ingénieur', 5),
        (6, 'Licence Professionnelle', 3)
    ]
    engine = init_database()
    session = get_session(engine)
    try:
        for id, nom, duree_annees in diplomes:
            diplome = session.query(Diplome).filter_by(id=id).first()
            if not diplome:
                diplome = Diplome(id=id, nom=nom, duree_annees=duree_annees)
                session.add(diplome)
        session.commit()
        print("Diplomes seeded successfully!")
    except Exception as e:
        print(f"An error occurred: {e}")
            
