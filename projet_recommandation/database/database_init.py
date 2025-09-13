from sqlalchemy import create_engine
from .sql_models import Base
import os

def init_database():
    """Initialise la base de données PostgreSQL"""
    database_url = os.getenv(
        'DATABASE_URL',
        f"postgresql://{os.getenv('POSTGRES_USER')}:{os.getenv('POSTGRES_PASSWORD')}@{os.getenv('POSTGRES_HOST')}:{os.getenv('POSTGRES_PORT')}/{os.getenv('POSTGRES_DB')}"
    )
    print(f"URL de connexion utilisée : {database_url}")  # DEBUG
    engine = create_engine(database_url)
    
    # Création des tables
    Base.metadata.create_all(engine)
    print("Base de données initialisée avec succès!")
    
    return engine

def get_session(engine):
    """Retourne une session de base de données"""
    from sqlalchemy.orm import sessionmaker
    Session = sessionmaker(bind=engine)
    return Session()