# Retail — Commandes et ventes par ville

Pipeline batch Databricks pour charger des fichiers CSV, enrichir les commandes et les ventes avec les clients, traiter les doublons de ventes et actualiser un dashboard par ville.

**Technologies :** Python, PySpark, SQL, Delta Lake, Unity Catalog, Lakeflow Jobs, dashboards Databricks.

![Dashboard](docs/images/dashboard.png)

## Fonctionnement

Trois tâches chargent les clients, commandes et ventes en parallèle. Deux branches exploitent ensuite les tables obtenues.

```mermaid
flowchart TD
    C[Clients] --> O[Jointure commandes]
    I[Commandes] --> O
    C --> S[Jointure ventes]
    V[Ventes] --> S
    O --> F[For each ville]
    S --> D{Doublons de sale_id ?}
    D -->|Oui| N[Suppression des doublons]
    N --> A[Agrégation des ventes]
    D -->|Non| B[Agrégation directe]
    F --> R[Actualisation du dashboard]
    A --> R
    B --> R
```

La jointure des commandes produit une liste de villes transmise avec `dbutils.jobs.taskValues`. La tâche `for_each_city` passe chaque valeur au paramètre `city` du notebook 09. Chaque itération calcule le montant de sa ville et remplace uniquement les lignes correspondantes dans `orders_by_city`.

La branche ventes compte les identifiants `sale_id` présents plusieurs fois. Si ce nombre est supérieur à zéro, elle supprime les doublons avant l'agrégation. Sinon, elle agrège directement la table jointe. Le même notebook 08 reçoit une table source différente selon la branche.

La tâche du dashboard utilise `NONE_FAILED` : une branche exclue par la condition ne bloque pas son exécution, et les dépendances doivent avoir terminé sans échec.

## Fichiers

| Dossier ou fichier | Contenu |
|---|---|
| `notebooks/` | 10 notebooks source Databricks, numérotés de 00 à 09 |
| `data/` | 3 CSV d'exemple |
| `resources/retail_pipeline.yml` | Tâches, dépendances, boucle et condition du job |
| `databricks.yml` | Configuration du bundle et variables du workspace cible |
| `dashboards/retail.lvdash.json` | Requêtes et visualisations du dashboard |
| `docs/images/` | Captures du dashboard et d'une exécution sans doublons |
| `docs/validation.md` | Résultats attendus et procédure de test |

## Données et résultats

Le jeu d'exemple contient 4 clients, 8 commandes et 7 lignes de ventes, dont une répétition exacte du `sale_id` 7001. Après suppression du doublon, il reste 6 ventes.

Le champ `state` contient ici les noms des villes. Les commandes et les ventes sont deux jeux d'exemple indépendants : leur différence ne représente pas des impayés.

| Ville | Montant des commandes | Montant des ventes après dédoublonnage |
|---|---:|---:|
| Casablanca | 1 020,00 | 940,00 |
| Rabat | 1 000,00 | 400,00 |
| Fès | 180,00 | 180,00 |
| **Total** | **2 200,00** | **1 520,00** |

## Reproduire dans Databricks

### 1. Préparer le stockage

Utiliser un workspace avec Unity Catalog, un calcul notebook serverless et un SQL warehouse. Le compte doit pouvoir créer un schéma, un volume et des tables dans le catalogue `workspace`.

Importer les fichiers de `notebooks/` comme notebooks Databricks. Conserver les marqueurs `Databricks notebook source`, `COMMAND` et `MAGIC` : ils définissent le format des cellules.

Exécuter `00_setup_retail` pour créer `workspace.retail` et le volume `workspace.retail.raw_files`. Charger ensuite les trois CSV du dossier `data/` dans ce volume, sans changer leurs noms.

Les chemins attendus sont `/Volumes/workspace/retail/raw_files/customers.csv`, `/Volumes/workspace/retail/raw_files/orders.csv` et `/Volumes/workspace/retail/raw_files/sales.csv`.

Le catalogue et le schéma sont fixes dans les notebooks et les requêtes du dashboard. Pour en choisir d'autres, adapter toutes ces références ensemble.

### 2. Créer les tables de sortie avant le dashboard

Exécuter les notebooks 01, 02 et 03, puis 04, 05, 06 et 07. Exécuter 08 avec `source_table = workspace.retail.customers_sales_clean`.

Le notebook 04 initialise une table `orders_by_city` vide. Pour cette première préparation manuelle, exécuter le notebook 09 successivement avec `city` égal à Casablanca, Rabat et Fès. Par la suite, le job effectue automatiquement ces trois itérations.

### 3. Importer et publier le dashboard

Importer `dashboards/retail.lvdash.json` dans les dashboards Databricks, choisir un SQL warehouse et exécuter les deux datasets. Vérifier les résultats, puis publier le dashboard. Relever son ID et celui du SQL warehouse pour la configuration du job.

### 4. Déployer le job

Le YAML est fourni au format bundle. Il ne s'agit pas d'un corps de requête JSON pour l'API Jobs. Les chemins relatifs des notebooks permettent au bundle de déployer le code du dépôt.

Avec la CLI Databricks installée et authentifiée sur le workspace cible, depuis la racine du projet :

```bash
databricks bundle validate -t dev --var="warehouse_id=VOTRE_WAREHOUSE_ID,dashboard_id=VOTRE_DASHBOARD_ID"
databricks bundle deploy -t dev --var="warehouse_id=VOTRE_WAREHOUSE_ID,dashboard_id=VOTRE_DASHBOARD_ID"
databricks bundle run -t dev retail_pipeline --var="warehouse_id=VOTRE_WAREHOUSE_ID,dashboard_id=VOTRE_DASHBOARD_ID"
```

`validate` contrôle la configuration ; `deploy` crée ou met à jour les ressources du bundle ; `run` lance le job. Ce déploiement crée un job distinct du job construit manuellement, sauf association explicite au job existant.

Une autre possibilité est de recréer les tâches dans l'interface à partir de `resources/retail_pipeline.yml`, en sélectionnant les notebooks importés, le warehouse et le dashboard du workspace cible. Les expressions `${var...}` doivent alors être remplacées par les IDs réels.

Aucun déclencheur ni abonnement de notification n'est configuré. Le job se lance à la demande.

## Vérification

Les deux branches, avec et sans doublons, ont été exécutées dans le workspace d'origine ; la boucle par ville et l'actualisation du dashboard ont réussi. Voir [les tests et résultats attendus](docs/validation.md).

Les fichiers du dépôt ont été contrôlés localement : syntaxe Python, lecture YAML et JSON, références entre tâches et totaux des CSV. La configuration du bundle reste à valider et à exécuter dans le workspace cible ; elle n'a pas été déployée depuis ce dossier.

## Choix et limites

- Les tables sont reconstruites à chaque exécution complète : il s'agit d'un traitement batch sur un petit jeu de données.
- Le contrôle qualité porte sur les répétitions de `sale_id`. Il ne couvre pas les valeurs nulles, les montants invalides ou les clients absents.
- `dropDuplicates(["sale_id"])` convient au doublon exact de l'exemple. Des lignes différentes avec le même identifiant nécessiteraient une règle métier pour choisir celle à conserver.
- La liste des villes est collectée sur le driver. Cette approche convient aux trois villes de l'exemple ; elle n'est pas destinée à une liste très volumineuse.
- Les villes utilisées sont renseignées et sans apostrophe. Le prédicat `replaceWhere` du notebook 09 doit être adapté avant d'accepter des valeurs arbitraires.
- La concurrence de la boucle et le nombre d'exécutions simultanées du job sont limités à 1. Le notebook 04 réinitialise la table des commandes par ville avant chaque boucle.
- Les droits d'accès et la publication du dashboard sont à configurer dans chaque workspace.

## Références

- [Configuration des bundles Databricks](https://docs.databricks.com/aws/en/dev-tools/bundles/settings)
- [Variables des bundles](https://docs.databricks.com/aws/en/dev-tools/bundles/variables)
- [Types de tâches](https://docs.databricks.com/aws/en/dev-tools/bundles/job-task-types)
