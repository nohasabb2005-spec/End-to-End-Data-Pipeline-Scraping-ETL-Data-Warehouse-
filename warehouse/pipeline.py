import pandas as pd
from sqlalchemy import create_engine, text
import logging
import os
import glob

# LOGGING SAFE INIT
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/warehouse.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# DB CONNECTION 
DB_USER = os.getenv("POSTGRES_USER", "etl_user")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "avito12")
DB_HOST = os.getenv("DB_HOST", "postgres")
DB_NAME = os.getenv("POSTGRES_DB", "avito_annonces")
DB_PORT = os.getenv("DB_PORT", "5432")

engine = create_engine(
    f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

# --- PRÉPARATION DU SCHÉMA (GESTION DES DÉPENDANCES) ---
with engine.begin() as conn:
    # On vide les tables sans les supprimer pour garder les contraintes (FK)
    # CASCADE s'occupe de vider la table de faits si on vide une dimension
    conn.execute(text("TRUNCATE TABLE bi_schema.fact_annonce, bi_schema.dim_temps, bi_schema.dim_localisations, bi_schema.dim_caracteristiques CASCADE;"))
    logging.info("Tables BI vidées (Truncate Cascade)")

# GET LAST SILVER FILE
folder = "data/silver"
files = glob.glob(os.path.join(folder, "*.csv"))
if not files:
    raise Exception("Aucun fichier silver trouvé")

latest_file = max(files, key=os.path.getmtime)
df = pd.read_csv(latest_file)

# DIMENSIONS
temps = df[['annee']].drop_duplicates().reset_index(drop=True)
temps['id_temps'] = temps.index + 1

localisation = df[['ville','quartier']].drop_duplicates().reset_index(drop=True)
localisation['id_localisation'] = localisation.index + 1

caracteristique = df[['etage','chambres','salles_bain']].drop_duplicates().reset_index(drop=True)
caracteristique['id_caracteristique'] = caracteristique.index + 1

# FACT BUILD
df = df.merge(temps, on='annee', how='left')
df = df.merge(localisation, on=['ville','quartier'], how='left')
df = df.merge(caracteristique, on=['etage','chambres','salles_bain'], how='left')

fact = df[[
    'id_temps', 'id_localisation', 'id_caracteristique',
    'prix', 'surface', 'prix_m2', 'lien'
]].drop_duplicates().reset_index(drop=True)
fact['id_fact'] = fact.index + 1

# LOAD BI 
temps.to_sql('dim_temps', engine, schema='bi_schema', if_exists='append', index=False)
localisation.to_sql('dim_localisations', engine, schema='bi_schema', if_exists='append', index=False)
caracteristique.to_sql('dim_caracteristiques', engine, schema='bi_schema', if_exists='append', index=False)
fact.to_sql('fact_annonce', engine, schema='bi_schema', if_exists='append', index=False)

logging.info("BI schema chargé via APPEND")

# ML TABLE 
obt = df[[
    'titre','ville','quartier','prix','surface',
    'chambres','salles_bain','etage','annee',
    'prix_m2','nb_pieces','surface_par_piece'
]].drop_duplicates()
obt.to_sql('ml_annonces', engine, schema='ml_schema', if_exists='replace', index=False)

# VALIDATION & CLEANUP (Inchangé)
with engine.connect() as conn:
    fact_count = conn.execute(text("SELECT COUNT(*) FROM bi_schema.fact_annonce")).fetchone()[0]
    logging.info(f"Validation : {fact_count} lignes en DB")

with engine.begin() as conn:
    conn.execute(text("TRUNCATE TABLE staging.staging_annonces"))

print("PIPELINE WAREHOUSE TERMINÉ")
