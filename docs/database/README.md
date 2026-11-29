# Jaweb — SQL de documentation et de test

Ce dossier contient une représentation SQL autonome de la base Jaweb,
destinée à l'exploration, à l'enseignement et aux tests. Elle ne contient
**aucune donnée de production, aucun secret et aucune clé d'API**.

## Fichiers

| Fichier | Rôle |
| ------- | ---- |
| `database.sql` | Recrée les 9 tables de l'application sur une base SQLite/libSQL vierge, avec les types, `NOT NULL`, `DEFAULT`, clés primaires/étrangères et les 11 index exacts. |
| `queries.sql` | Jeu de données **entièrement fictif** puis requêtes de démonstration commentées en français (élèves actifs, classes, modules/exercices, soumissions, statistiques, moyennes, non-soumetteurs, classements) et exemples de mise à jour, d'archivage et de nettoyage. |
| `test_sql.py` | Validateur autonome (bibliothèque standard Python uniquement) qui exécute les deux fichiers SQL sur une base temporaire et vérifie les résultats. |

Les noms fictifs (`Élève Démo 01`, `enseignant.demo`, …) et les empreintes
factices ne correspondent à aucune personne réelle.

## Utilisation

Depuis la racine du dépôt :

```sh
python3 docs/database/test_sql.py
```

Depuis ce dossier :

```sh
cd docs/database
python3 test_sql.py
```

Le script crée une base temporaire, exécute `database.sql` avec
`executescript`, puis exécute `queries.sql` instruction par instruction
(à l'aide de `sqlite3.complete_statement`) pour capturer les résultats des
requêtes marquées `-- @check: …`. Il vérifie ensuite les contraintes sur une
seconde base en mémoire : `PRAGMA foreign_keys = ON`, rejet d'une clé
étrangère invalide, rejet d'un rôle invalide, score hors de `[0, 1]`, nom
d'utilisateur en doublon et identifiant de configuration singleton invalide.
Il affiche un rapport `PASS`/`FAIL` et retourne un code de sortie `0` en cas
de réussite, `1` sinon.

## Schéma et contraintes

`database.sql` reflète exactement `apps/api/src/db/schema.ts` et les migrations
générées `0000_baseline.sql` … `0005_boards.sql` : 9 tables, aucun ajout ni
oubli de colonne. Les tables sont créées dans un ordre dépendance-sûr (les
migrations générées créent parfois un enfant avant son parent), ce qui rend le
fichier exécutable directement avec `PRAGMA foreign_keys = ON`.

Les migrations générées par Drizzle **ne contiennent aucun `CHECK`** et
**font foi pour l'application**. Les contraintes `CHECK` ajoutées ici
documentent les invariants déjà validés par les schémas zod (énums de rôles,
de statuts, de types de questions, de fournisseurs, score réel dans `[0, 1]`,
drapeaux `0/1`, singleton `id = 'grading'`). Toute donnée valide pour
l'application les respecte. La règle « au plus un exercice en direct par
classe » est appliquée dans une transaction côté serveur et ne peut pas être
exprimée par un `CHECK` ; elle n'est donc pas représentée ici non plus.

## Archivage plutôt que suppression

Les exemples de `UPDATE` illustrent l'archivage (`archived_at`) et la
révocation des sessions, conformément au service `students.ts`. La dernière
section de `queries.sql` montre comment supprimer **uniquement** les lignes
dont l'identifiant commence par `demo-` : c'est un nettoyage de démonstration,
pas une pratique applicative. L'application archive les modules, exercices,
comptes et soumissions au lieu de les supprimer.
