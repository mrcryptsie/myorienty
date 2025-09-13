--
-- PostgreSQL database dump
--

\restrict Hn4SRMs2HY3r3QIdccZPBkl0zmJfMVSG1pnkaES1RZO9CDongAET1aLvPgPgMYq

-- Dumped from database version 16.10 (Ubuntu 16.10-0ubuntu0.24.04.1)
-- Dumped by pg_dump version 16.10 (Ubuntu 16.10-0ubuntu0.24.04.1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: public; Type: SCHEMA; Schema: -; Owner: postgres
--

-- *not* creating schema, since initdb creates it


ALTER SCHEMA public OWNER TO postgres;

--
-- Name: SCHEMA public; Type: COMMENT; Schema: -; Owner: postgres
--

COMMENT ON SCHEMA public IS '';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: aspirations_textuelles; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.aspirations_textuelles (
    id integer NOT NULL,
    etudiant_id integer,
    aspiration_texte text NOT NULL,
    deleted_at timestamp without time zone,
    created_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.aspirations_textuelles OWNER TO postgres;

--
-- Name: aspirations_textuelles_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.aspirations_textuelles_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.aspirations_textuelles_id_seq OWNER TO postgres;

--
-- Name: aspirations_textuelles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.aspirations_textuelles_id_seq OWNED BY public.aspirations_textuelles.id;


--
-- Name: debouche; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.debouche (
    id integer NOT NULL,
    filiere_id integer,
    nom character varying(255) NOT NULL,
    description text,
    salaire_min double precision,
    salaire_max double precision,
    created_at timestamp without time zone DEFAULT now(),
    updated_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.debouche OWNER TO postgres;

--
-- Name: debouche_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.debouche_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.debouche_id_seq OWNER TO postgres;

--
-- Name: debouche_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.debouche_id_seq OWNED BY public.debouche.id;


--
-- Name: diplome; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.diplome (
    id integer NOT NULL,
    nom character varying(255) NOT NULL,
    duree_annees integer,
    created_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.diplome OWNER TO postgres;

--
-- Name: diplome_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.diplome_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.diplome_id_seq OWNER TO postgres;

--
-- Name: diplome_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.diplome_id_seq OWNED BY public.diplome.id;


--
-- Name: etablissement; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.etablissement (
    id integer NOT NULL,
    nom character varying(255) NOT NULL,
    universite_id integer,
    created_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.etablissement OWNER TO postgres;

--
-- Name: etablissement_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.etablissement_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.etablissement_id_seq OWNER TO postgres;

--
-- Name: etablissement_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.etablissement_id_seq OWNED BY public.etablissement.id;


--
-- Name: etudiant; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.etudiant (
    id integer NOT NULL,
    nom character varying(255) NOT NULL,
    prenom character varying(255) NOT NULL,
    email character varying(255),
    serie_id integer,
    created_at timestamp without time zone DEFAULT now(),
    updated_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.etudiant OWNER TO postgres;

--
-- Name: etudiant_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.etudiant_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.etudiant_id_seq OWNER TO postgres;

--
-- Name: etudiant_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.etudiant_id_seq OWNED BY public.etudiant.id;


--
-- Name: filiere; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.filiere (
    id integer NOT NULL,
    nom character varying(255) NOT NULL,
    description text,
    secteur character varying(100),
    etablissement_id integer,
    universite_id integer,
    diplome_id integer,
    mode_entree_id integer,
    quota_bourses integer,
    quota_places integer,
    etat_marche character varying(50),
    taux_emploi double precision DEFAULT 0.5,
    salaire_moyen double precision DEFAULT 30000,
    embedding bytea,
    active boolean DEFAULT true,
    created_at timestamp without time zone DEFAULT now(),
    updated_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.filiere OWNER TO postgres;

--
-- Name: filiere_aspiration_mot_cle; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.filiere_aspiration_mot_cle (
    id integer NOT NULL,
    filiere_id integer,
    aspiration character varying(255) NOT NULL,
    created_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.filiere_aspiration_mot_cle OWNER TO postgres;

--
-- Name: filiere_aspiration_mot_cle_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.filiere_aspiration_mot_cle_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.filiere_aspiration_mot_cle_id_seq OWNER TO postgres;

--
-- Name: filiere_aspiration_mot_cle_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.filiere_aspiration_mot_cle_id_seq OWNED BY public.filiere_aspiration_mot_cle.id;


--
-- Name: filiere_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.filiere_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.filiere_id_seq OWNER TO postgres;

--
-- Name: filiere_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.filiere_id_seq OWNED BY public.filiere.id;


--
-- Name: filiere_matiere_requise; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.filiere_matiere_requise (
    id integer NOT NULL,
    filiere_id integer,
    serie_id integer,
    matiere_ids jsonb NOT NULL,
    created_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.filiere_matiere_requise OWNER TO postgres;

--
-- Name: filiere_matiere_requise_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.filiere_matiere_requise_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.filiere_matiere_requise_id_seq OWNER TO postgres;

--
-- Name: filiere_matiere_requise_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.filiere_matiere_requise_id_seq OWNED BY public.filiere_matiere_requise.id;


--
-- Name: matiere; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.matiere (
    id integer NOT NULL,
    nom character varying(255) NOT NULL,
    created_at timestamp without time zone DEFAULT now(),
    updated_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.matiere OWNER TO postgres;

--
-- Name: matiere_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.matiere_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.matiere_id_seq OWNER TO postgres;

--
-- Name: matiere_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.matiere_id_seq OWNED BY public.matiere.id;


--
-- Name: mode_entree; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.mode_entree (
    id integer NOT NULL,
    nom character varying(255) NOT NULL,
    created_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.mode_entree OWNER TO postgres;

--
-- Name: mode_entree_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.mode_entree_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.mode_entree_id_seq OWNER TO postgres;

--
-- Name: mode_entree_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.mode_entree_id_seq OWNED BY public.mode_entree.id;


--
-- Name: recommandation; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.recommandation (
    id integer NOT NULL,
    etudiant_id integer,
    filiere_id integer,
    score double precision NOT NULL,
    details jsonb NOT NULL,
    created_at timestamp without time zone DEFAULT now(),
    updated_at timestamp without time zone DEFAULT now(),
    CONSTRAINT recommandation_score_check CHECK (((score >= (0)::double precision) AND (score <= (1)::double precision)))
);


ALTER TABLE public.recommandation OWNER TO postgres;

--
-- Name: recommandation_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.recommandation_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.recommandation_id_seq OWNER TO postgres;

--
-- Name: recommandation_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.recommandation_id_seq OWNED BY public.recommandation.id;


--
-- Name: releves_notes; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.releves_notes (
    id integer NOT NULL,
    etudiant_id integer,
    matiere_id integer,
    note double precision NOT NULL,
    created_at timestamp without time zone DEFAULT now(),
    CONSTRAINT releves_notes_note_check CHECK (((note >= (0)::double precision) AND (note <= (20)::double precision)))
);


ALTER TABLE public.releves_notes OWNER TO postgres;

--
-- Name: releves_notes_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.releves_notes_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.releves_notes_id_seq OWNER TO postgres;

--
-- Name: releves_notes_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.releves_notes_id_seq OWNED BY public.releves_notes.id;


--
-- Name: serie; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.serie (
    id integer NOT NULL,
    nom character varying(255) NOT NULL,
    created_at timestamp without time zone DEFAULT now(),
    updated_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.serie OWNER TO postgres;

--
-- Name: serie_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.serie_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.serie_id_seq OWNER TO postgres;

--
-- Name: serie_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.serie_id_seq OWNED BY public.serie.id;


--
-- Name: serie_matiere; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.serie_matiere (
    id integer NOT NULL,
    serie_id integer,
    matiere_id integer,
    coefficient integer DEFAULT 1 NOT NULL,
    created_at timestamp without time zone DEFAULT now(),
    updated_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.serie_matiere OWNER TO postgres;

--
-- Name: serie_matiere_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.serie_matiere_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.serie_matiere_id_seq OWNER TO postgres;

--
-- Name: serie_matiere_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.serie_matiere_id_seq OWNED BY public.serie_matiere.id;


--
-- Name: type_univ; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.type_univ (
    id integer NOT NULL,
    nom character varying(255) NOT NULL,
    created_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.type_univ OWNER TO postgres;

--
-- Name: type_univ_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.type_univ_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.type_univ_id_seq OWNER TO postgres;

--
-- Name: type_univ_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.type_univ_id_seq OWNED BY public.type_univ.id;


--
-- Name: universite; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.universite (
    id integer NOT NULL,
    nom character varying(255) NOT NULL,
    localisation character varying(255),
    type_univ_id integer,
    created_at timestamp without time zone DEFAULT now(),
    updated_at timestamp without time zone DEFAULT now()
);


ALTER TABLE public.universite OWNER TO postgres;

--
-- Name: universite_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.universite_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.universite_id_seq OWNER TO postgres;

--
-- Name: universite_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.universite_id_seq OWNED BY public.universite.id;


--
-- Name: aspirations_textuelles id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.aspirations_textuelles ALTER COLUMN id SET DEFAULT nextval('public.aspirations_textuelles_id_seq'::regclass);


--
-- Name: debouche id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.debouche ALTER COLUMN id SET DEFAULT nextval('public.debouche_id_seq'::regclass);


--
-- Name: diplome id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.diplome ALTER COLUMN id SET DEFAULT nextval('public.diplome_id_seq'::regclass);


--
-- Name: etablissement id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etablissement ALTER COLUMN id SET DEFAULT nextval('public.etablissement_id_seq'::regclass);


--
-- Name: etudiant id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etudiant ALTER COLUMN id SET DEFAULT nextval('public.etudiant_id_seq'::regclass);


--
-- Name: filiere id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere ALTER COLUMN id SET DEFAULT nextval('public.filiere_id_seq'::regclass);


--
-- Name: filiere_aspiration_mot_cle id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere_aspiration_mot_cle ALTER COLUMN id SET DEFAULT nextval('public.filiere_aspiration_mot_cle_id_seq'::regclass);


--
-- Name: filiere_matiere_requise id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere_matiere_requise ALTER COLUMN id SET DEFAULT nextval('public.filiere_matiere_requise_id_seq'::regclass);


--
-- Name: matiere id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.matiere ALTER COLUMN id SET DEFAULT nextval('public.matiere_id_seq'::regclass);


--
-- Name: mode_entree id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.mode_entree ALTER COLUMN id SET DEFAULT nextval('public.mode_entree_id_seq'::regclass);


--
-- Name: recommandation id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recommandation ALTER COLUMN id SET DEFAULT nextval('public.recommandation_id_seq'::regclass);


--
-- Name: releves_notes id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.releves_notes ALTER COLUMN id SET DEFAULT nextval('public.releves_notes_id_seq'::regclass);


--
-- Name: serie id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.serie ALTER COLUMN id SET DEFAULT nextval('public.serie_id_seq'::regclass);


--
-- Name: serie_matiere id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.serie_matiere ALTER COLUMN id SET DEFAULT nextval('public.serie_matiere_id_seq'::regclass);


--
-- Name: type_univ id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.type_univ ALTER COLUMN id SET DEFAULT nextval('public.type_univ_id_seq'::regclass);


--
-- Name: universite id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.universite ALTER COLUMN id SET DEFAULT nextval('public.universite_id_seq'::regclass);


--
-- Name: aspirations_textuelles aspirations_textuelles_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.aspirations_textuelles
    ADD CONSTRAINT aspirations_textuelles_pkey PRIMARY KEY (id);


--
-- Name: debouche debouche_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.debouche
    ADD CONSTRAINT debouche_pkey PRIMARY KEY (id);


--
-- Name: diplome diplome_nom_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.diplome
    ADD CONSTRAINT diplome_nom_key UNIQUE (nom);


--
-- Name: diplome diplome_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.diplome
    ADD CONSTRAINT diplome_pkey PRIMARY KEY (id);


--
-- Name: etablissement etablissement_nom_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etablissement
    ADD CONSTRAINT etablissement_nom_key UNIQUE (nom);


--
-- Name: etablissement etablissement_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etablissement
    ADD CONSTRAINT etablissement_pkey PRIMARY KEY (id);


--
-- Name: etudiant etudiant_email_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etudiant
    ADD CONSTRAINT etudiant_email_key UNIQUE (email);


--
-- Name: etudiant etudiant_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etudiant
    ADD CONSTRAINT etudiant_pkey PRIMARY KEY (id);


--
-- Name: filiere_aspiration_mot_cle filiere_aspiration_mot_cle_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere_aspiration_mot_cle
    ADD CONSTRAINT filiere_aspiration_mot_cle_pkey PRIMARY KEY (id);


--
-- Name: filiere_matiere_requise filiere_matiere_requise_filiere_id_serie_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere_matiere_requise
    ADD CONSTRAINT filiere_matiere_requise_filiere_id_serie_id_key UNIQUE (filiere_id, serie_id);


--
-- Name: filiere_matiere_requise filiere_matiere_requise_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere_matiere_requise
    ADD CONSTRAINT filiere_matiere_requise_pkey PRIMARY KEY (id);


--
-- Name: filiere filiere_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere
    ADD CONSTRAINT filiere_pkey PRIMARY KEY (id);


--
-- Name: matiere matiere_nom_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.matiere
    ADD CONSTRAINT matiere_nom_key UNIQUE (nom);


--
-- Name: matiere matiere_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.matiere
    ADD CONSTRAINT matiere_pkey PRIMARY KEY (id);


--
-- Name: mode_entree mode_entree_nom_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.mode_entree
    ADD CONSTRAINT mode_entree_nom_key UNIQUE (nom);


--
-- Name: mode_entree mode_entree_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.mode_entree
    ADD CONSTRAINT mode_entree_pkey PRIMARY KEY (id);


--
-- Name: recommandation recommandation_etudiant_id_filiere_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recommandation
    ADD CONSTRAINT recommandation_etudiant_id_filiere_id_key UNIQUE (etudiant_id, filiere_id);


--
-- Name: recommandation recommandation_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recommandation
    ADD CONSTRAINT recommandation_pkey PRIMARY KEY (id);


--
-- Name: releves_notes releves_notes_etudiant_id_matiere_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.releves_notes
    ADD CONSTRAINT releves_notes_etudiant_id_matiere_id_key UNIQUE (etudiant_id, matiere_id);


--
-- Name: releves_notes releves_notes_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.releves_notes
    ADD CONSTRAINT releves_notes_pkey PRIMARY KEY (id);


--
-- Name: serie_matiere serie_matiere_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.serie_matiere
    ADD CONSTRAINT serie_matiere_pkey PRIMARY KEY (id);


--
-- Name: serie_matiere serie_matiere_serie_id_matiere_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.serie_matiere
    ADD CONSTRAINT serie_matiere_serie_id_matiere_id_key UNIQUE (serie_id, matiere_id);


--
-- Name: serie serie_nom_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.serie
    ADD CONSTRAINT serie_nom_key UNIQUE (nom);


--
-- Name: serie serie_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.serie
    ADD CONSTRAINT serie_pkey PRIMARY KEY (id);


--
-- Name: type_univ type_univ_nom_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.type_univ
    ADD CONSTRAINT type_univ_nom_key UNIQUE (nom);


--
-- Name: type_univ type_univ_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.type_univ
    ADD CONSTRAINT type_univ_pkey PRIMARY KEY (id);


--
-- Name: universite universite_nom_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.universite
    ADD CONSTRAINT universite_nom_key UNIQUE (nom);


--
-- Name: universite universite_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.universite
    ADD CONSTRAINT universite_pkey PRIMARY KEY (id);


--
-- Name: aspirations_textuelles aspirations_textuelles_etudiant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.aspirations_textuelles
    ADD CONSTRAINT aspirations_textuelles_etudiant_id_fkey FOREIGN KEY (etudiant_id) REFERENCES public.etudiant(id) ON DELETE CASCADE;


--
-- Name: debouche debouche_filiere_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.debouche
    ADD CONSTRAINT debouche_filiere_id_fkey FOREIGN KEY (filiere_id) REFERENCES public.filiere(id) ON DELETE CASCADE;


--
-- Name: etablissement etablissement_universite_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etablissement
    ADD CONSTRAINT etablissement_universite_id_fkey FOREIGN KEY (universite_id) REFERENCES public.universite(id);


--
-- Name: etudiant etudiant_serie_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.etudiant
    ADD CONSTRAINT etudiant_serie_id_fkey FOREIGN KEY (serie_id) REFERENCES public.serie(id);


--
-- Name: filiere_aspiration_mot_cle filiere_aspiration_mot_cle_filiere_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere_aspiration_mot_cle
    ADD CONSTRAINT filiere_aspiration_mot_cle_filiere_id_fkey FOREIGN KEY (filiere_id) REFERENCES public.filiere(id) ON DELETE CASCADE;


--
-- Name: filiere filiere_diplome_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere
    ADD CONSTRAINT filiere_diplome_id_fkey FOREIGN KEY (diplome_id) REFERENCES public.diplome(id);


--
-- Name: filiere filiere_etablissement_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere
    ADD CONSTRAINT filiere_etablissement_id_fkey FOREIGN KEY (etablissement_id) REFERENCES public.etablissement(id);


--
-- Name: filiere_matiere_requise filiere_matiere_requise_filiere_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere_matiere_requise
    ADD CONSTRAINT filiere_matiere_requise_filiere_id_fkey FOREIGN KEY (filiere_id) REFERENCES public.filiere(id) ON DELETE CASCADE;


--
-- Name: filiere_matiere_requise filiere_matiere_requise_serie_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere_matiere_requise
    ADD CONSTRAINT filiere_matiere_requise_serie_id_fkey FOREIGN KEY (serie_id) REFERENCES public.serie(id) ON DELETE CASCADE;


--
-- Name: filiere filiere_mode_entree_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere
    ADD CONSTRAINT filiere_mode_entree_id_fkey FOREIGN KEY (mode_entree_id) REFERENCES public.mode_entree(id);


--
-- Name: filiere filiere_universite_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.filiere
    ADD CONSTRAINT filiere_universite_id_fkey FOREIGN KEY (universite_id) REFERENCES public.universite(id);


--
-- Name: recommandation recommandation_etudiant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recommandation
    ADD CONSTRAINT recommandation_etudiant_id_fkey FOREIGN KEY (etudiant_id) REFERENCES public.etudiant(id) ON DELETE CASCADE;


--
-- Name: recommandation recommandation_filiere_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.recommandation
    ADD CONSTRAINT recommandation_filiere_id_fkey FOREIGN KEY (filiere_id) REFERENCES public.filiere(id) ON DELETE CASCADE;


--
-- Name: releves_notes releves_notes_etudiant_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.releves_notes
    ADD CONSTRAINT releves_notes_etudiant_id_fkey FOREIGN KEY (etudiant_id) REFERENCES public.etudiant(id) ON DELETE CASCADE;


--
-- Name: releves_notes releves_notes_matiere_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.releves_notes
    ADD CONSTRAINT releves_notes_matiere_id_fkey FOREIGN KEY (matiere_id) REFERENCES public.matiere(id) ON DELETE CASCADE;


--
-- Name: serie_matiere serie_matiere_matiere_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.serie_matiere
    ADD CONSTRAINT serie_matiere_matiere_id_fkey FOREIGN KEY (matiere_id) REFERENCES public.matiere(id) ON DELETE CASCADE;


--
-- Name: serie_matiere serie_matiere_serie_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.serie_matiere
    ADD CONSTRAINT serie_matiere_serie_id_fkey FOREIGN KEY (serie_id) REFERENCES public.serie(id) ON DELETE CASCADE;


--
-- Name: universite universite_type_univ_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.universite
    ADD CONSTRAINT universite_type_univ_id_fkey FOREIGN KEY (type_univ_id) REFERENCES public.type_univ(id);


--
-- Name: SCHEMA public; Type: ACL; Schema: -; Owner: postgres
--

REVOKE USAGE ON SCHEMA public FROM PUBLIC;


--
-- PostgreSQL database dump complete
--

\unrestrict Hn4SRMs2HY3r3QIdccZPBkl0zmJfMVSG1pnkaES1RZO9CDongAET1aLvPgPgMYq

