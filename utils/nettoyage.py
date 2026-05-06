import pandas as pd
def feature_engineering(df):
    import datetime
    
    annee_actuelle = datetime.datetime.now().year

    # prix/m²
    df['prix_m2'] = df['prix'] / df['surface']

    # âge
    if 'annee_construction' in df.columns:
        df['annee_construction'] = pd.to_numeric(df['annee_construction'], errors='coerce')
        df['age_bien'] = annee_actuelle - df['annee_construction']

   

    # variables métier
    df['nb_pieces'] = df['chambres'] + df['salles_bain']
    df['surface_par_piece'] = df['surface'] / df['nb_pieces']

    return df