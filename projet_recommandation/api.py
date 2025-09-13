from flask import Flask, request, jsonify
from flask_cors import CORS
import os

from database.database_init import init_database, get_session
from services.recommender_engine import RecommenderEngine
from models.embedding_model import EmbeddingModel
from models.reinforcement_learning import ReinforcementLearningAgent

app = Flask(__name__)
CORS(app)

# Initialize components once
try:
    engine = init_database()
    session = get_session(engine)
except Exception:
    # Fallback: if DATABASE_URL/env are not set or DB unavailable, create a local sqlite DB
    import tempfile, os
    sqlite_path = os.path.join(os.path.dirname(__file__), 'local_dev.db')
    os.environ['DATABASE_URL'] = os.environ.get('DATABASE_URL') or f'sqlite:///{sqlite_path}'
    engine = init_database()
    session = get_session(engine)
embedding_model = EmbeddingModel()
rl_agent = ReinforcementLearningAgent(state_dim=384*2+4, action_dim=10)
recommender = RecommenderEngine(embedding_model, rl_agent)


@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    """Expects JSON: { "nom":..., "prenom":..., "serie_id":..., "releves_notes": [{matiere_id, note}], "aspirations": [text], "preferences": [{type_preference, valeur}] }
    Returns: list of recommendations (as recommender.recommend_for_student output)
    """
    data = request.get_json(force=True)
    if not data:
        return jsonify({'error': 'Payload JSON requis'}), 400

    # Create or find a temporary student in DB
    try:
        student = recommender.create_and_store_student({
            'nom': data.get('nom', 'Inconnu'),
            'prenom': data.get('prenom', 'Test'),
            'serie_id': data.get('serie_id') or data.get('serie') or 1,
            'releves_notes': data.get('releves_notes', []),
            'aspirations': [{'aspiration_texte': a} for a in data.get('aspirations', [])],
            'preferences': data.get('preferences', [])
        })
    except Exception as e:
        return jsonify({'error': 'Impossible de créer l\'étudiant', 'details': str(e)}), 500

    # Gather filieres accessible for the student's serie
    from database.sql_models import Filiere, FiliereMatiereRequise
    serie_id = student.serie_id
    fmr_list = session.query(FiliereMatiereRequise).filter_by(serie_id=serie_id).all()
    accessible = set([fmr.filiere_id for fmr in fmr_list])
    filieres = session.query(Filiere).filter(Filiere.id.in_(accessible)).all()

    recs = recommender.recommend_for_student(student, filieres, top_n=8, epsilon=0.05)
    return jsonify({'recommendations': recs})


@app.route('/api/feedback', methods=['POST'])
def api_feedback():
    """Expects JSON: { "recommandation_id": int, "liked": true/false }
    """
    data = request.get_json(force=True)
    if not data:
        return jsonify({'error': 'Payload JSON requis'}), 400
    rec_id = data.get('recommandation_id') or data.get('id')
    liked = data.get('liked')
    if rec_id is None or liked is None:
        return jsonify({'error': 'recommandation_id et liked sont requis'}), 400
    try:
        ok = recommender.store_feedback_for_recommendation(int(rec_id), bool(liked))
    except Exception as e:
        return jsonify({'error': 'Erreur lors du stockage', 'details': str(e)}), 500
    if not ok:
        return jsonify({'error': 'Recommandation introuvable'}), 404
    return jsonify({'ok': True})


if __name__ == '__main__':
    port = int(os.environ.get('FLASK_PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
