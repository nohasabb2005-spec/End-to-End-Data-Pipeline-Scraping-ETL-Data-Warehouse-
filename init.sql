-- ========================
-- STAGING
-- ========================
CREATE SCHEMA IF NOT EXISTS staging;

CREATE TABLE IF NOT EXISTS staging.staging_annonces (
    titre TEXT,
    ville VARCHAR(100),
    quartier VARCHAR(100),
    prix DECIMAL(12,2),
    surface DECIMAL(12,2),
    chambres INT,
    salles_bain INT,
    etage INT,
    annee INT,
    lien TEXT
);

-- ========================
-- BI SCHEMA (DATA WAREHOUSE)
-- ========================
CREATE SCHEMA IF NOT EXISTS bi_schema;

CREATE TABLE IF NOT EXISTS bi_schema.dim_temps(
    id_temps SERIAL PRIMARY KEY,
    annee INT
);

CREATE TABLE IF NOT EXISTS bi_schema.dim_localisations(
    id_localisation SERIAL PRIMARY KEY,
    ville VARCHAR(100),
    quartier VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS bi_schema.dim_caracteristiques(
    id_caracteristique SERIAL PRIMARY KEY,
    etage INT,
    chambres INT,
    salles_bain INT
);

CREATE TABLE IF NOT EXISTS bi_schema.fact_annonce(
    id_fact SERIAL PRIMARY KEY,
    id_temps INT,
    id_localisation INT,
    id_caracteristique INT,
    prix DECIMAL(12,2),
    surface DECIMAL(12,2),
    prix_m2 DECIMAL(12,2),
    lien TEXT,

    FOREIGN KEY (id_temps) REFERENCES bi_schema.dim_temps(id_temps),
    FOREIGN KEY (id_localisation) REFERENCES bi_schema.dim_localisations(id_localisation),
    FOREIGN KEY (id_caracteristique) REFERENCES bi_schema.dim_caracteristiques(id_caracteristique)
);

-- ========================
-- ML SCHEMA
-- ========================
CREATE SCHEMA IF NOT EXISTS ml_schema;

CREATE TABLE IF NOT EXISTS ml_schema.ml_annonces (
    titre TEXT,
    ville VARCHAR(100),
    quartier VARCHAR(100),
    prix DECIMAL(12,2),
    surface DECIMAL(12,2),
    chambres INT,
    salles_bain INT,
    etage INT,
    annee INT,
    prix_m2 DECIMAL(12,2),
    nb_pieces INT,
    surface_par_piece DECIMAL(12,2)
);