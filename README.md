

#  Projet BookWorld
## Description 
Ce projet a pour objectif de construire un pipeline de traitement de données permettant :

- l'extraction des ventes depuis un fichier CSV ;
- la lecture de données de référence depuis une base SQLite ;
- le scraping des prix depuis le site BooksToScrape ;
- la récupération du taux de change GBP/EUR via l'API Frankfurter ;
- le calcul d'indicateurs métier ;
- la création d'une base de données finale ;
- l'exposition des résultats via une API REST Flask.

## Installation
Installer les dépendances : 

``` pip install -r requirements.txt```

## Exécution du pipeline 

```python pipeline.py```
 

Le pipeline :

- charge les ventes depuis le CSV ;
- récupère les données du référentiel SQLite ;
- scrape les prix des livres ;
- récupère le taux de change GBP/EUR ;
- calcule les indicateurs métier ;
- génère la base finale bookworld_final.db.

## Calcul du chiffre d'affaires 
Le chiffre d'affaires est calculé selon la formule : 
##  CA = Quantité x Prix unitaire x (1 - Taux de remise) 
Le taux de change GBP/EUR est récupéré dynamiquement via l'API Frankfurter lors de l'exécution du pipeline.
# Cas particuliers 
### Code pays NL
Le code pays NL est présent dans les ventes mais absent du référentiel countries.  
Afin de conserver ces ventes dans les indicateurs, la valeur : 
```Unknown```
 est utilisée pour country_name
### Code pays PT 
Le code pays PT est présent dans le référentiel mais apparaît avec : 
is_active = 0
Les ventes ont néanmoins été conservées afin de ne pas altérer l'historique des données.

# Lancement de l'API

```python api.py```
 
# Vérification de l'API 

```curl http://127.0.0.1:5000/health```

Réponse attendue :

{
  "status": "ok",
  "message": "API BookWorld opérationnelle"
}
# Exemple avec authentification
1. Démarrer l'API : 
```python api.py```
2. Ouvrir un nouveau terminal 
3. Exécuter la requête suivante : 
```curl -H "Authorization: bookworld123" http://127.0.0.1:5000/sales-by-country```
Cette requête permet d'obtenir les indicateurs de ventes agrégés par pays au format JSON.
# Structure du projet 
.
├── api.py
├── pipeline.py
├── sales_raw.csv
├── bookworld_reference.db
├── bookworld_final.db
├── schema_final.sql
├── queries.sql
├── requirements.txt
├── README.md
└── notebook.ipynb

