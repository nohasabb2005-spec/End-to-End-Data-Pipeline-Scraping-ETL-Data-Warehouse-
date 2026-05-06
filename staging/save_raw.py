import pandas as pd
import psycopg2
import logging
import os
import glob

# LOGGING SAFE
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    filename="logs/staging.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# ENV VARIABLES
DB_HOST = os.getenv("DB_HOST", "postgres")
DB_NAME = os.getenv("POSTGRES_DB", "avito_annonces")
DB_USER = os.getenv("POSTGRES_USER", "etl_user")
DB_PASS = os.getenv("POSTGRES_PASSWORD", "avito12")
DB_PORT = os.getenv("DB_PORT", "5432")

# GET LAST FILE
folder = "data/bronze"
files = glob.glob(os.path.join(folder, "*.csv"))

if not files:
    logging.error("Aucun fichier CSV trouvé")
    raise Exception("Aucun fichier CSV trouvé dans data/bronze")

latest_file = max(files, key=os.path.getmtime)
logging.info(f"Fichier utilisé: {latest_file}")

# LOAD DATA
df = pd.read_csv(latest_file)

# --- NETTOYAGE COMPLET ---
# 1. Supprimer les doublons sur le lien
df = df.drop_duplicates(subset=["lien"])


cols_numeriques = ['prix', 'surface', 'chambres', 'salles_bain', 'etage']

for col in cols_numeriques:
    if col in df.columns:
        df[col] = df[col].astype(str).str.replace(r'[^\d]', '', regex=True)
        df[col] = pd.to_numeric(df[col], errors='coerce')

# 3. Gérer les valeurs manquantes (remplacer NaN par 0 pour SQL)
df[cols_numeriques] = df[cols_numeriques].fillna(0)

logging.info(f"{len(df)} lignes prêtes pour insertion après nettoyage numérique")

# DB CONNECTION
conn = None
try:
    conn = psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        port=DB_PORT
    )
    cursor = conn.cursor()

    # INSERT 
    data = list(df[[
        "titre", "prix", "ville", "surface",
        "chambres", "salles_bain", "etage",
        "annee", "lien"
    ]].itertuples(index=False, name=None))

    cursor.executemany("""
        INSERT INTO staging.staging_annonces 
        (titre, prix, ville, surface, chambres, salles_bain, etage, annee, lien)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    """, data)

    conn.commit()
    logging.info("STAGING DONE SUCCESSFULLY")

except Exception as e:
    logging.error(f"Erreur lors de l'insertion : {e}")
    if conn:
        conn.rollback()
    raise e
finally:
    if conn:
        cursor.close()
        conn.close()

print("STAGING TERMINÉ")
