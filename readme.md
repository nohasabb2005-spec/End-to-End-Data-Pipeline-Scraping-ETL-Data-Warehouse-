# 🏠 End-to-End Data Pipeline – Avito Immobilier

## 📌 Contexte du projet

Avito.ma est une plateforme majeure de petites annonces au Maroc. Les données immobilières publiées sont riches mais souvent **non structurées**, ce qui nécessite un traitement avancé avant toute analyse.

Ce projet consiste à concevoir un **pipeline de données complet** permettant de transformer des données issues du scraping en une architecture prête pour :

* 📊 **Business Intelligence (Power BI)**
* 🤖 **Machine Learning**

---

## 🧠 Architecture du pipeline

Le pipeline suit une architecture moderne en plusieurs couches :

```
Source → Extract → Staging → Clean → Data Warehouse
```

### 🔄 Flux global

1. **Extract (Scraping)**
   Collecte des annonces immobilières depuis Avito.ma via Selenium

2. **Staging**
   Stockage des données brutes dans PostgreSQL

3. **Clean (Silver Layer)**
   Nettoyage et transformation des données

4. **Warehouse (Gold Layer)**
   Chargement dans deux schémas :

   * `bi_schema` (modèle décisionnel)
   * `ml_schema` (dataset ML)

---

## 📁 Structure du projet

```
project/
│
├── extract/            # Scraping (Selenium)
├── staging/            # Chargement des données brutes en DB
├── clean/              # Nettoyage et transformation
│
├── data/
│   ├── bronze/         # Données brutes CSV
│   ├── silver/         # Données nettoyées
│   └── gold/           # (optionnel)
│
├── logs/               # Logs du pipeline
├── init.sql            # Initialisation DB
├──warehouse/
|    |--Dockerfile
|____|__pipeline.py        # Chargement Data Warehouse
├── docker-compose.yml  # Orchestration
├── requirements.txt
└── README.md
|__.gitignore
```

---

## 🐳 Environnement & Déploiement

### ✔️ Prérequis

* Docker & Docker Compose
* Python 3.10+

### ▶️ Lancer le pipeline

```bash
docker-compose up --build
```

---

## 🗄️ Base de données

Le projet utilise **PostgreSQL** avec les schémas suivants :

### 🔹 staging

* `staging_annonces` → données brutes


### 🔹 bi_schema (BI)

* `fact_annonce`
* `dim_temps`
* `dim_localisations`
* `dim_caracteristiques`

👉 Modèle : **Star Schema**

### 🔹 ml_schema (ML)

* `ml_annonces` → One Big Table (OBT)

---

## 🧹 Nettoyage des données

* Suppression des doublons
* Gestion des valeurs nulles
* Conversion des types (prix, surface…)
* Standardisation des variables
* Calcul de nouvelles features :

  * `prix_m2`
  * `surface_par_piece`

---

## ⚙️ Feature Engineering

Variables créées :

* Prix par m²
* Nombre de pièces
* Surface par pièce
* Variables géographiques

---

## 📊 Data Warehouse

### ✔️ BI Schema

Modèle dimensionnel en étoile :

* Table de faits : `fact_annonce`
* Dimensions :

  * `dim_temps`
  * `dim_localisations`
  * `dim_caracteristiques`

👉 Optimisé pour **Power BI**

---

### ✔️ ML Schema

* Table unique (OBT)
* Données prêtes pour Machine Learning

👉 Aucune transformation ML appliquée (fait en aval)

---

## 🔁 Automatisation du pipeline

* Orchestration via Docker Compose
* Exécution séquentielle :

  ```
  extract → staging → clean → warehouse
  ```
* Logs à chaque étape
* Retry automatique en cas d’échec
* Réexécution possible via Docker

---

## 🧪 Validation des données

### ✔️ Cohérence

* Comparaison du nombre de lignes entre tables

### ✔️ Qualité

* Vérification des valeurs invalides (prix ≤ 0, surface ≤ 0)

### ✔️ Intégrité

* Vérification des relations entre tables

### ✔️ Complétude

* Vérification des données ML

---

## 🧹 Gestion de la zone staging

Après chargement :

* Suppression des données :

```sql
TRUNCATE TABLE staging.staging_annonces;
```

ou

* Réutilisation avec historisation

---

## 🔐 Conformité & RGPD

* Aucune donnée personnelle collectée
* Données publiques uniquement
* Minimisation des données
* Logs pour traçabilité
* Respect des principes RGPD

---

## 🚀 Améliorations possibles

* Intégration Airflow (orchestration avancée)
* Ajout de nouvelles dimensions (Dim_Temps complète)
* Dashboard Power BI
* Modèle Machine Learning (prédiction des prix)
* API Flask pour exposition des données

---

## 👩‍💻 Auteur

Nouhaila Sabbar

---
