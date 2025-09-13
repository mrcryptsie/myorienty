import os

# Structure du projet
project_structure = {
    "projet_recommandation": {
        "database": ["sql_models.py", "database_init.py", "chroma_setup.py"],
        "data": ["ingestion.py", "preprocessing.py", "chroma_manager.py"],
        "models": ["reinforcement_learning.py", "embedding_model.py", "model_evaluator.py"],
        "services": ["recommender_engine.py", "feedback_handler.py"],
        "training": ["rl_trainer.py", "training_pipeline.py", "data_generator.py"],
        "utils": ["config.py", "logger.py", "metrics.py"],
        "scripts": ["populate_database.py", "run_training.py"],
        # fichiers à la racine
        ".": ["main.py", "requirements.txt", "README.md"]
    }
}


def create_project(structure, root="."):
    for folder, contents in structure.items():
        base_path = os.path.join(root, folder)

        # Créer le dossier principal du projet
        if not os.path.exists(base_path):
            os.makedirs(base_path)
            print(f"📁 Dossier créé : {base_path}")

        for sub, files in contents.items():
            if sub == ".":  # fichiers à la racine du projet
                for file in files:
                    file_path = os.path.join(base_path, file)
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write("")
                    print(f"📄 Fichier créé : {file_path}")
            else:
                subfolder_path = os.path.join(base_path, sub)
                os.makedirs(subfolder_path, exist_ok=True)
                print(f"📁 Dossier créé : {subfolder_path}")

                for file in files:
                    file_path = os.path.join(subfolder_path, file)
                    with open(file_path, "w", encoding="utf-8") as f:
                        f.write("")
                    print(f"📄 Fichier créé : {file_path}")


if __name__ == "__main__":
    create_project(project_structure)
