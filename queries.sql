-- ======================================
-- Projet BookWorld
-- Requêtes réellement utilisées
-- ======================================

-- Vérification des tables disponibles

SELECT name
FROM sqlite_master
WHERE type = 'table';

-- Récupération des informations pays
-- utilisées pour enrichir les ventes

SELECT
    country_code,
    country_name,
    currency_code,
    vat_rate,
    region,
    is_active
FROM countries;

-- Les tables channels et category_rules
-- ont été consultées dans le cadre de l'exploration
-- du référentiel mais ne sont pas utilisées
-- dans la construction de la table finale.
