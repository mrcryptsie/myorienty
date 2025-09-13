from sqlalchemy import create_engine, Column, Integer, String, Float, Text, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime
import json

Base = declarative_base()

class TypeUniv(Base):
    __tablename__ = 'type_univ'
    id = Column(Integer, primary_key=True)
    nom = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    universites = relationship("Universite", back_populates="type_univ")

class Diplome(Base):
    __tablename__ = 'diplome'
    id = Column(Integer, primary_key=True)
    nom = Column(String(100), unique=True, nullable=False)
    duree_annees = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    filieres = relationship("Filiere", back_populates="diplome")

class ModeEntree(Base):
    __tablename__ = 'mode_entree'
    id = Column(Integer, primary_key=True)
    nom = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    filieres = relationship("Filiere", back_populates="mode_entree")

class Universite(Base):
    __tablename__ = 'universite'
    id = Column(Integer, primary_key=True)
    nom = Column(String(200), unique=True, nullable=False)
    localisation = Column(String(100))
    type_univ_id = Column(Integer, ForeignKey('type_univ.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    type_univ = relationship("TypeUniv", back_populates="universites")
    etablissements = relationship("Etablissement", back_populates="universite")
    filieres = relationship("Filiere", back_populates="universite")

class Etablissement(Base):
    __tablename__ = 'etablissement'
    id = Column(Integer, primary_key=True)
    nom = Column(String(200), unique=True, nullable=False)
    universite_id = Column(Integer, ForeignKey('universite.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    universite = relationship("Universite", back_populates="etablissements")
    filieres = relationship("Filiere", back_populates="etablissement")

class Serie(Base):
    __tablename__ = 'serie'
    id = Column(Integer, primary_key=True)
    nom = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    etudiants = relationship("Etudiant", back_populates="serie")
    series_matieres = relationship("SerieMatiere", back_populates="serie")

class Matiere(Base):
    __tablename__ = 'matiere'
    id = Column(Integer, primary_key=True)
    nom = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    series_matieres = relationship("SerieMatiere", back_populates="matiere")
    releves_notes = relationship("ReleveNote", back_populates="matiere")

class SerieMatiere(Base):
    __tablename__ = 'serie_matiere'
    id = Column(Integer, primary_key=True)
    serie_id = Column(Integer, ForeignKey('serie.id'))
    matiere_id = Column(Integer, ForeignKey('matiere.id'))
    coefficient = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    serie = relationship("Serie", back_populates="series_matieres")
    matiere = relationship("Matiere", back_populates="series_matieres")

class Etudiant(Base):
    __tablename__ = 'etudiant'
    id = Column(Integer, primary_key=True)
    nom = Column(String(100), nullable=False)
    prenom = Column(String(100), nullable=False)
    email = Column(String(150), unique=True)
    serie_id = Column(Integer, ForeignKey('serie.id'))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    serie = relationship("Serie", back_populates="etudiants")
    releves_notes = relationship("ReleveNote", back_populates="etudiant")
    aspirations = relationship("AspirationTextuelle", back_populates="etudiant")
    preferences = relationship("PreferenceEtude", back_populates="etudiant")
    recommandations = relationship("Recommandation", back_populates="etudiant")

class ReleveNote(Base):
    __tablename__ = 'releves_notes'
    id = Column(Integer, primary_key=True)
    etudiant_id = Column(Integer, ForeignKey('etudiant.id'))
    matiere_id = Column(Integer, ForeignKey('matiere.id'))
    note = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    etudiant = relationship("Etudiant", back_populates="releves_notes")
    matiere = relationship("Matiere", back_populates="releves_notes")

class AspirationTextuelle(Base):
    __tablename__ = 'aspirations_textuelles'
    id = Column(Integer, primary_key=True)
    etudiant_id = Column(Integer, ForeignKey('etudiant.id'))
    aspiration_texte = Column(Text, nullable=False)
    deleted_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    etudiant = relationship("Etudiant", back_populates="aspirations")

class PreferenceEtude(Base):
    __tablename__ = 'preferences_etudes'
    id = Column(Integer, primary_key=True)
    etudiant_id = Column(Integer, ForeignKey('etudiant.id'))
    type_preference = Column(String(50), nullable=False)
    valeur = Column(String(100), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    etudiant = relationship("Etudiant", back_populates="preferences")

class Filiere(Base):
    __tablename__ = 'filiere'
    id = Column(Integer, primary_key=True)
    nom = Column(String(200), nullable=False)
    description = Column(Text)
    secteur = Column(String(100))
    etablissement_id = Column(Integer, ForeignKey('etablissement.id'))
    universite_id = Column(Integer, ForeignKey('universite.id'))
    diplome_id = Column(Integer, ForeignKey('diplome.id'))
    mode_entree_id = Column(Integer, ForeignKey('mode_entree.id'))
    quota_bourses = Column(Integer)
    quota_places = Column(Integer)
    etat_marche = Column(String(50))
    taux_emploi = Column(Float, default=0.5)
    salaire_moyen = Column(Float, default=30000)
    embedding = Column(JSON)  # Stockage des embeddings en JSON
    active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    etablissement = relationship("Etablissement", back_populates="filieres")
    universite = relationship("Universite", back_populates="filieres")
    diplome = relationship("Diplome", back_populates="filieres")
    mode_entree = relationship("ModeEntree", back_populates="filieres")
    matieres_requises = relationship("FiliereMatiereRequise", back_populates="filiere")
    aspirations_cles = relationship("FiliereAspirationMotCle", back_populates="filiere")
    debouches = relationship("Debouche", back_populates="filiere")
    recommandations = relationship("Recommandation", back_populates="filiere")

class FiliereMatiereRequise(Base):
    __tablename__ = 'filiere_matiere_requise'
    id = Column(Integer, primary_key=True)
    filiere_id = Column(Integer, ForeignKey('filiere.id'))
    serie_id = Column(Integer, ForeignKey('serie.id'))
    matiere_ids = Column(JSON, nullable=False)  # Liste des IDs de matières en JSON
    created_at = Column(DateTime, default=datetime.utcnow)
    
    filiere = relationship("Filiere", back_populates="matieres_requises")
    serie = relationship("Serie")

class FiliereAspirationMotCle(Base):
    __tablename__ = 'filiere_aspiration_mot_cle'
    id = Column(Integer, primary_key=True)
    filiere_id = Column(Integer, ForeignKey('filiere.id'))
    aspiration = Column(String(200), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    filiere = relationship("Filiere", back_populates="aspirations_cles")

class Debouche(Base):
    __tablename__ = 'debouche'
    id = Column(Integer, primary_key=True)
    filiere_id = Column(Integer, ForeignKey('filiere.id'))
    nom = Column(String(200), nullable=False)
    description = Column(Text)
    salaire_min = Column(Float)
    salaire_max = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    filiere = relationship("Filiere", back_populates="debouches")

class Recommandation(Base):
    __tablename__ = 'recommandation'
    id = Column(Integer, primary_key=True)
    etudiant_id = Column(Integer, ForeignKey('etudiant.id'))
    filiere_id = Column(Integer, ForeignKey('filiere.id'))
    score = Column(Float, nullable=False)
    details = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    etudiant = relationship("Etudiant", back_populates="recommandations")
    filiere = relationship("Filiere", back_populates="recommandations")