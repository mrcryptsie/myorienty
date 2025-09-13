import numpy as np
from typing import List, Dict, Tuple
from sklearn.metrics.pairwise import cosine_similarity
from models.embedding_model import EmbeddingModel
from models.reinforcement_learning import ReinforcementLearningAgent
from database.sql_models import Etudiant, Filiere
from tqdm import tqdm

class RecommenderEngine:
    def __init__(self, embedding_model: EmbeddingModel, rl_agent: ReinforcementLearningAgent):
        self.embedding_model = embedding_model
        self.rl_agent = rl_agent
        self.bonus_malus = {
            'Innovant': 0.20,
            'Croissance': 0.15,
            'Stable': 0.05,
            'Saturé': -0.10,
            'En déclin': -0.15
        }

    def create_state_vector(self, student: Etudiant, filiere: Filiere, student_embedding: np.ndarray, filiere_embedding: np.ndarray) -> np.ndarray:
        academic_fit = self._calculate_academic_fit(student, filiere)
        market_fit = self._calculate_market_fit(filiere)
        preference_fit = self._calculate_preference_fit(student, filiere)
        similarity = self.embedding_model.get_similarity(student_embedding, filiere_embedding)
        return np.concatenate([
            student_embedding,
            filiere_embedding,
            [similarity, academic_fit, market_fit, preference_fit]
        ])

    def recommend_for_student(self, student: 'Etudiant', filieres: list, top_n: int = 5, epsilon: float = 0.1) -> list:
        import heapq
        from database.sql_models import FiliereMatiereRequise
        from database.chroma_setup import ChromaDBManager
        from database.database_init import get_session, init_database
        chroma = ChromaDBManager()
        engine = init_database()
        session = get_session(engine)
        serie_id = student.serie_id
        accessible_filiere_ids = set()
        fmr_list = session.query(FiliereMatiereRequise).filter_by(serie_id=serie_id).all()
        for fmr in fmr_list:
            accessible_filiere_ids.add(fmr.filiere_id)
        filieres_accessibles = [f for f in filieres if f.id in accessible_filiere_ids]
        student_embedding = None
        chroma_id = f"student_{student.id}"
        try:
            result = chroma.student_embeddings.get(ids=[chroma_id])
            if result and result['embeddings']:
                student_embedding = np.array(result['embeddings'][0])
        except Exception:
            student_embedding = None
        if student_embedding is None:
            student_embedding = self._get_student_embedding(student)
            chroma.store_student_embedding(student.id, student_embedding.tolist(), {'serie_id': student.serie_id})
        heap = []
        # Barre de progression esthétique
        for filiere in tqdm(filieres_accessibles, desc="Calcul des recommandations", ncols=80, colour="green"):
            filiere_chroma_id = f"filiere_{filiere.id}"
            filiere_embedding = None
            try:
                result = chroma.filiere_embeddings.get(ids=[filiere_chroma_id])
                if result and result['embeddings']:
                    filiere_embedding = np.array(result['embeddings'][0])
            except Exception:
                filiere_embedding = None
            if filiere_embedding is None:
                filiere_embedding = self._get_filiere_embedding(filiere)
                chroma.store_filiere_embedding(filiere.id, filiere_embedding.tolist(), {'secteur': filiere.secteur})
            state = self.create_state_vector(student, filiere, student_embedding, filiere_embedding)
            action = self.rl_agent.choose_action(state, epsilon)
            score = self._calculate_final_score(student, filiere, action, student_embedding, filiere_embedding)
            details = self._get_score_details(student, filiere, score)
            item = (score, filiere.id, filiere, details)
            if len(heap) < top_n:
                heapq.heappush(heap, item)
            else:
                heapq.heappushpop(heap, item)
        sorted_recs = sorted(heap, key=lambda x: x[0], reverse=True)
        final_recommendations = []
        for score, filiere_id, filiere, details in sorted_recs:
            explication = self._generate_explanation(student, filiere, score, details)
            final_recommendations.append({
                'filiere_id': filiere.id,
                'filiere_nom': filiere.nom,
                'score': score,
                'details': details,
                'explication': explication,
                'etablissement': details.get('etablissement_nom'),
                'universite': details.get('universite_nom'),
                'debouches': details.get('debouches', [])
            })
        return final_recommendations

    def _calculate_final_score(self, student: Etudiant, filiere: Filiere, action: int, student_embedding: np.ndarray, filiere_embedding: np.ndarray) -> float:
        rl_score = action / 9.0
        similarity = self.embedding_model.get_similarity(student_embedding, filiere_embedding)
        academic_fit = self._calculate_academic_fit(student, filiere)
        market_fit = self._calculate_market_fit(filiere)
        preference_fit = self._calculate_preference_fit(student, filiere)
        base_score = (
            0.25 * rl_score +
            0.20 * similarity +
            0.20 * academic_fit +
            0.20 * market_fit +
            0.15 * preference_fit
        )
        market_bonus = self.bonus_malus.get(filiere.etat_marche, 0.0)
        final_score = base_score * (1 + market_bonus)
        return max(0.0, min(1.0, final_score))

    def _calculate_academic_fit(self, student: Etudiant, filiere: Filiere) -> float:
        matiere_ids = []
        for fmr in filiere.matieres_requises:
            if hasattr(fmr, 'serie_id') and fmr.serie_id == student.serie_id:
                matiere_ids = fmr.matiere_ids
                break
        notes = {rn.matiere_id: rn.note for rn in getattr(student, 'releves_notes', [])}
        coefs = {sm.matiere_id: sm.coefficient for sm in getattr(student.serie, 'series_matieres', [])}
        s_np, s_c, count = 0.0, 0.0, 0
        for mid in matiere_ids:
            if mid in notes:
                note = notes[mid]
                coef = float(coefs.get(mid, 1))
                s_np += note * coef
                s_c += coef
                count += 1
        if s_c == 0:
            return 0.0
        moy = s_np / s_c
        return float(min(1.0, max(0.0, moy / 20.0)))

    def _calculate_market_fit(self, filiere: Filiere) -> float:
        t_emp_final = float(getattr(filiere, 'taux_emploi', 0.5))
        sal_moy_final = float(getattr(filiere, 'salaire_moyen', 300000))
        sal_norm = min(1.0, max(0.0, sal_moy_final / 1500000.0))
        market_score = (t_emp_final * 0.6) + (sal_norm * 0.4)
        return float(market_score)

    def _calculate_preference_fit(self, student: Etudiant, filiere: Filiere) -> float:
        prefs = {p.type_preference: p.valeur for p in getattr(student, 'preferences', [])}
        pref_type_univ = prefs.get('type_univ')
        pref_loc = prefs.get('localisation', '').strip().lower()
        fil_univ = getattr(filiere, 'universite', None)
        if not pref_type_univ and not pref_loc:
            return 0.5
        if not fil_univ:
            return 0.0
        match_type = 1.0 if pref_type_univ and str(getattr(fil_univ, 'type_univ_id', '')) == pref_type_univ else 0.0
        match_loc = 1.0 if pref_loc and (pref_loc in (getattr(fil_univ, 'localisation', '') or '').lower()) else 0.0
        num_prefs = bool(pref_type_univ) + bool(pref_loc)
        if num_prefs == 2:
            return (match_type + match_loc) / 2.0
        elif num_prefs == 1:
            return match_type if pref_type_univ else match_loc
        return 0.5

    def _calculate_aspiration_fit(self, student: Etudiant, filiere: Filiere) -> float:
        aspirations_etu = ". ".join([a.aspiration_texte for a in getattr(student, 'aspirations', [])]).strip()
        aspirations_fil = " ".join([a.aspiration for a in getattr(filiere, 'aspirations_cles', [])]).strip()
        if not aspirations_etu or not aspirations_fil:
            return 0.0
        emb_etu = self.embedding_model.encode_single(aspirations_etu)
        emb_fil = self.embedding_model.encode_single(aspirations_fil)
        return self.embedding_model.get_similarity(emb_etu, emb_fil)

    def _get_student_embedding(self, student: Etudiant) -> np.ndarray:
        notes_text = ", ".join([f"{rn.matiere.nom}: {rn.note}" for rn in student.releves_notes])
        aspirations_text = ". ".join([a.aspiration_texte for a in student.aspirations])
        profile_text = f"{student.prenom} {student.nom}. {student.serie.nom}. {notes_text}. {aspirations_text}"
        return self.embedding_model.encode_single(profile_text)

    def _get_filiere_embedding(self, filiere: Filiere) -> np.ndarray:
        aspirations_text = " ".join([a.aspiration for a in filiere.aspirations_cles])
        debouches_text = " ".join([d.nom for d in filiere.debouches])
        filiere_text = f"{filiere.nom}. {filiere.description}. {filiere.secteur}. {aspirations_text}. {debouches_text}"
        return self.embedding_model.encode_single(filiere_text)

    def _get_score_details(self, student: Etudiant, filiere: Filiere, score: float) -> Dict:
        return {
            'academic_score': self._calculate_academic_fit(student, filiere),
            'market_score': self._calculate_market_fit(filiere),
            'preference_score': self._calculate_preference_fit(student, filiere),
            'similarity_score': self.embedding_model.get_similarity(
                self._get_student_embedding(student), self._get_filiere_embedding(filiere)),
            'marche_bonus_value': self.bonus_malus.get(filiere.etat_marche, 0.0),
            'etat_marche': filiere.etat_marche,
            'quota_bourses': filiere.quota_bourses,
            'quota_places_fpp': filiere.quota_places,
            'mode_entree_nom': filiere.mode_entree.nom if filiere.mode_entree else 'N/A',
            'etablissement_nom': filiere.etablissement.nom if filiere.etablissement else 'N/A',
            'universite_nom': filiere.universite.nom if filiere.universite else 'N/A',
            'debouches': [d.nom for d in filiere.debouches]
        }

    def _generate_explanation(self, student: Etudiant, filiere: Filiere, score: float, details: Dict) -> str:
        nom_filiere = filiere.nom
        etab_nom = details.get('etablissement_nom', 'N/A')
        ac_s = details.get('academic_score', 0.0)
        mkt_s = details.get('market_score', 0.0)
        pref_s = details.get('preference_score', 0.0)
        sim_s = details.get('similarity_score', 0.0)
        etat_m = details.get('etat_marche', 'Stable')
        mkt_b = details.get('marche_bonus_value', 0.0)
        quota_b = details.get('quota_bourses')
        quota_fpp = details.get('quota_places_fpp')
        mode_entree = details.get('mode_entree_nom', 'N/A')
        universite_nom = details.get('universite_nom', 'N/A')
        debouches = details.get('debouches', [])
        explication = (
            f"### Analyse Détaillée pour {student.prenom} concernant la filière : **{nom_filiere}**\n"
            f"Cette filière obtient un **score global d'adéquation de {score*100:.1f}%** basé sur votre profil.\n"
            f"---\n"
            f"**1. Adéquation Académique :**\n   {ac_s*100:.0f}%\n"
            f"**2. Marché :**\n   {mkt_s*100:.0f}% ({etat_m}, bonus {mkt_b*100:+.0f})\n"
            f"**3. Préférences :**\n   {pref_s*100:.0f}%\n"
            f"**4. Similarité sémantique :**\n   {sim_s*100:.0f}%\n"
            f"**5. Quota bourses :** {quota_b}, Quota FPP : {quota_fpp}\n"
            f"**6. Mode d'entrée :** {mode_entree}\n"
            f"**7. Université :** {universite_nom}\n"
            f"**8. Débouchés :** {', '.join(debouches)}\n"
            f"---\n"
            f"_Conseil : Ce score et cette analyse sont des outils d'aide à la décision. Votre intérêt personnel pour la filière, une investigation plus poussée sur les programmes et les conditions d'admission réelles auprès des établissements sont essentiels._"
        )
        return explication

    def _store_recommendations_in_db(self, student: Etudiant, recommendations: List[Dict]):
        from database.sql_models import Recommandation
        Recommandation.query.filter_by(etudiant_id=student.id).delete()
        recs_to_create = []
        for rec in recommendations:
            r = Recommandation(
                etudiant_id=student.id,
                filiere_id=rec['filiere_id'],
                score=rec['score'],
                details=rec['details']
            )
            recs_to_create.append(r)
        Recommandation.bulk_save_objects(recs_to_create)
        print(f"{len(recs_to_create)} recommandations stockées pour l'étudiant {student.id}.")

    def store_feedback_for_recommendation(self, recommandation_id: int, liked_status: bool):
        from database.sql_models import Recommandation
        rec = Recommandation.query.get(recommandation_id)
        if rec:
            rec.feedback_like = liked_status
            rec.save()
            return True
        else:
            return False

    def create_and_store_student(self, infos: Dict) -> 'Etudiant':
        """
        Crée un nouvel étudiant à partir d'un dictionnaire d'infos et le stocke en base.
        infos doit contenir : nom, prenom, serie_id, releves_notes, aspirations, preferences
        """
        from database.database_init import get_session, init_database
        from database.sql_models import Etudiant, ReleveNote, AspirationTextuelle, PreferenceEtude, Serie, SerieMatiere
        engine = init_database()
        session = get_session(engine)
        # Création de l'étudiant
        etudiant = Etudiant(
            nom=infos.get('nom'),
            prenom=infos.get('prenom'),
            serie_id=infos.get('serie_id')
        )
        # Ajout des relevés de notes
        etudiant.releves_notes = []
        for rn in infos.get('releves_notes', []):
            etudiant.releves_notes.append(ReleveNote(
                matiere_id=rn['matiere_id'],
                note=rn['note']
            ))
        # Ajout des aspirations
        etudiant.aspirations = []
        for asp in infos.get('aspirations', []):
            etudiant.aspirations.append(AspirationTextuelle(
                aspiration_texte=asp['aspiration_texte']
            ))
        # Ajout des préférences
        etudiant.preferences = []
        for pref in infos.get('preferences', []):
            etudiant.preferences.append(PreferenceEtude(
                type_preference=pref['type_preference'],
                valeur=pref['valeur']
            ))
        # Stockage en base
        session.add(etudiant)
        session.commit()
        print(f"Nouvel étudiant créé et stocké : {etudiant.prenom} {etudiant.nom} (ID: {etudiant.id})")
        print(f"Votre ID étudiant à conserver pour la prochaine utilisation : {etudiant.id}")
        return etudiant

    def get_or_create_student(self) -> 'Etudiant':
        """
        Demande à l'utilisateur s'il veut entrer son ID ou créer un nouvel étudiant.
        Retourne l'objet Etudiant correspondant.
        """
        from database.database_init import get_session, init_database
        from database.sql_models import Etudiant
        engine = init_database()
        session = get_session(engine)
        print("Bienvenue dans le système de recommandation universitaire.")
        choix = input("Avez-vous déjà un compte étudiant ? (o/n) : ").strip().lower()
        if choix == 'o':
            id_str = input("Veuillez entrer votre ID étudiant : ").strip()
            try:
                etudiant = session.query(Etudiant).get(int(id_str))
                if etudiant:
                    print(f"Étudiant trouvé : {etudiant.prenom} {etudiant.nom} (ID: {etudiant.id})")
                    return etudiant
                else:
                    print("Aucun étudiant trouvé avec cet ID. Veuillez créer un nouveau profil.")
            except Exception:
                print("ID invalide. Création d'un nouveau profil.")
        print("Création d'un nouveau profil étudiant.")
        infos = self._ask_student_infos()
        etudiant = self.create_and_store_student(infos)
        print(f"Étudiant créé : {etudiant.prenom} {etudiant.nom} (ID: {etudiant.id})")
        return etudiant

    def _ask_student_infos(self) -> Dict:
        """
        Demande à l'utilisateur de renseigner les infos nécessaires pour créer un étudiant.
        Affiche la liste des séries, puis demande les notes pour chaque matière requise de la série choisie.
        """
        infos = {}
        infos['nom'] = input("Nom : ").strip()
        infos['prenom'] = input("Prénom : ").strip()
        # Afficher les séries disponibles
        try:
            from database.database_init import get_session, init_database
            from database.sql_models import Serie, SerieMatiere, Matiere
            engine = init_database()
            session = get_session(engine)
            series = session.query(Serie).all()
            print("Séries disponibles :")
            for s in series:
                print(f"  {s.id} : {s.nom}")
        except Exception as e:
            print(f"Impossible d'afficher les séries. Veuillez entrer l'ID manuellement. Erreur : {e}")
        serie_id = input("ID de la série : ").strip()
        infos['serie_id'] = serie_id
        # Récupérer les matières de la série choisie
        matieres = []
        try:
            serie_matieres = session.query(SerieMatiere).filter_by(serie_id=serie_id).all()
            matiere_ids = [sm.matiere_id for sm in serie_matieres]
            matieres = session.query(Matiere).filter(Matiere.id.in_(matiere_ids)).all()
        except Exception as e:
            print(f"Impossible d'afficher les matières de la série. Erreur : {e}")
        infos['releves_notes'] = []
        print("Entrez les notes pour chaque matière de la série :")
        for m in matieres:
            note = input(f"Note pour {m.nom} : ").strip()
            infos['releves_notes'].append({'matiere_id': m.id, 'note': float(note)})
        infos['aspirations'] = []
        print("Entrez vos aspirations (texte). Tapez 'fin' pour terminer.")
        while True:
            asp = input("Aspiration (ou 'fin') : ").strip()
            if asp == 'fin':
                break
            infos['aspirations'].append({'aspiration_texte': asp})
        infos['preferences'] = []
        print("Entrez vos préférences (type_preference, valeur). Tapez 'fin' pour terminer.")
        while True:
            tp = input("Type de préférence (ou 'fin') : ").strip()
            if tp == 'fin':
                break
            val = input("Valeur : ").strip()
            infos['preferences'].append({'type_preference': tp, 'valeur': val})
        return infos