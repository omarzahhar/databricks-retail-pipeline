# Validation du pipeline

## Avec doublons

Avec les CSV fournis, `duplicate_count` doit être égal à 1 : il compte les identifiants répétés, pas le nombre total de lignes en trop. La condition `has_duplicates` prend la branche vraie. `drop_duplicates` et `transform_sales_clean` réussissent ; `transform_sales_direct` est exclue. La table nettoyée contient 6 lignes et les ventes totalisent 1 520,00.

## Sans doublons

Pour reproduire le second scénario, créer une copie de test de `sales.csv` en supprimant seulement la dernière ligne, répétition de 7001. Remplacer temporairement le CSV du volume par cette copie et lancer le job complet. `duplicate_count` doit être égal à 0 ; `transform_sales_direct` réussit, tandis que `drop_duplicates` et `transform_sales_clean` sont exclues. Les totaux restent identiques au scénario nettoyé.

Rétablir ensuite le CSV original dans le volume et relancer le job. Le test sans doublons observé dans le workspace d'origine avait été effectué par dédoublonnage temporaire dans l'ingestion ; cette modification de test a été retirée de la version fournie.

![Exécution sans doublons](images/pipeline-sans-doublons.png)

## Contrôler les sorties

Dans un notebook SQL ou l'éditeur SQL :

```sql
SELECT * FROM workspace.retail.orders_by_city ORDER BY state;
SELECT * FROM workspace.retail.sales_by_city ORDER BY state;
SELECT COUNT(*) AS nombre_villes FROM workspace.retail.orders_by_city;
SELECT SUM(montant_total) AS total_commandes FROM workspace.retail.orders_by_city;
SELECT SUM(montant_total) AS total_ventes FROM workspace.retail.sales_by_city;
```

Résultats attendus : 3 villes, total commandes 2 200,00 et total ventes 1 520,00. Le dashboard doit présenter les mêmes montants. Une nouvelle exécution complète doit conserver ces résultats, sans accumuler les agrégats précédents.

## Ajustements apportés aux exports

Le calcul de la liste des villes, présent deux fois dans le notebook 04, a été conservé une seule fois. La lecture exploratoire du CSV dans 00 a été retirée pour permettre la création du volume avant l'import des fichiers. Les marqueurs des notebooks ont été conservés.

Le YAML reprend le graphe du job exporté, avec des chemins relatifs et des variables pour les IDs du dashboard et du warehouse. La concurrence maximale du job est explicitement fixée à 1. Les options d'abonnement vides ont été omises.

Ces ajustements et la configuration portable n'ont pas fait l'objet d'une nouvelle exécution Databricks depuis ce dossier. Ils doivent être validés dans le workspace cible avant utilisation.
