# Rapport Jaweb — source et génération

Ce dossier contient un rapport académique français sur le projet **Jaweb (جاوب)**,
avec sa source éditable et un script de génération reproductible.

## Fichiers

| Fichier | Rôle |
| ------- | ---- |
| `content_fr.py` | **Source éditoriale** : couverture, sections, paragraphes, listes, tableaux, extraits SQL et légendes, sous forme de données Python structurées. |
| `generate_report.py` | Générateur `python-docx` : importe `content_fr`, applique les styles, le sommaire automatique, les en-têtes/pieds de page, les figures et le QR code. |
| `Jaweb_Project_Report.docx` | Document Word généré (artefact, ne pas éditer à la main). |
| `../diagrams/architecture.svg` / `.png` | Schéma d'architecture dessiné à la main. |
| `../diagrams/er-diagram.svg` / `.png` | Modèle entité-relation des 9 tables, dessiné à la main. |
| `../assets/jaweb-qr.svg` / `.png` | QR code de `https://jaweb-olive.vercel.app/`. |

## Régénérer

```sh
# Une seule dépendance Python :
python3 -m pip install python-docx

# Depuis la racine du dépôt :
python3 docs/report/generate_report.py
```

Le script réécrit `docs/report/Jaweb_Project_Report.docx` et affiche le nombre
de figures, tableaux et exemples SQL produits.

### Où modifier le contenu

Éditer **uniquement `content_fr.py`** pour le texte, les tableaux ou les extraits
SQL, puis relancer le générateur. Les blocs acceptés sont : `h2`, `p`,
`bullets`, `steps`, `table`, `sql`, `figure`, `note`, `pagebreak`. Les légendes
sont numérotées automatiquement (`Figure N`, `Tableau N`, `Encadré N`).

Le sommaire est un champ Word (`TOC \o "1-3" \h \z \u`) avec
`updateFields=true` : Word le met à jour à l'ouverture. Si le sommaire affiche
encore le texte d'invite, faire un clic droit dessus → **Mettre à jour le champ**.

## Régénérer les figures et le QR code

```sh
rsvg-convert -z 2 -o docs/diagrams/architecture.png docs/diagrams/architecture.svg
rsvg-convert -z 2 -o docs/diagrams/er-diagram.png  docs/diagrams/er-diagram.svg
python3 docs/assets/generate_qr.py   # nécessite segno
```

## Avertissement

**Aucune capture d'écran n'a été fabriquée.** Le dépôt ne contient pas de
captures réelles de l'interface ; les deux figures du rapport sont des
diagrammes SVG authentiques, convertis en PNG uniquement pour l'insertion dans
Word. Ne pas remplacer ces diagrammes par des simulations d'écran.

Les faits du rapport sont vérifiés contre le code (`schema.ts`, migrations,
services, `TODO.md`, `ROADMAP.md`), pas uniquement contre `AGENTS.md`. Deux
défauts ouverts et la désactivation volontaire de la notation LLM sont
explicitement documentés en section 9.7. Les champs d'identité de la couverture
sont des placeholders « À compléter ».
