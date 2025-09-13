from dotenv import load_dotenv; load_dotenv()
from database.database_init import get_session, init_database
from database.sql_models import Base
from sqlalchemy import text

def main():
    print("Flush de toutes les tables du projet...")
    engine = init_database()
    session = get_session(engine)
    # Récupère toutes les tables du modèle
    tables = Base.metadata.sorted_tables
    with engine.connect() as conn:
        conn.execute(text("SET session_replication_role = replica;"))
        for table in tables:
            print(f"Truncate table: {table.name}")
            conn.execute(text(f"TRUNCATE TABLE {table.name} RESTART IDENTITY CASCADE;"))
        conn.execute(text("SET session_replication_role = DEFAULT;"))
    print("Flush terminé.")
