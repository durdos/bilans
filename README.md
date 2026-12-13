# Mes bilans du dimanche

Les bilans hebdomadaires de mon cycle de musculation (Tempo), une page par semaine, gardés ici pour ne dépendre d'aucun compte Claude.

**Les lire :** https://durdos.github.io/bilans/

## Ce qu'il y a dans ce dépôt

- `index.html` : la liste de tous les bilans, du plus récent au plus ancien.
- `index.json` : la même liste en données (semaine, dates, verdict, levier, défi, décisions, chemins des fichiers).
- `semaines/AAAA-MM-JJ-sNN.html` : le bilan complet d'une semaine, en infographie (la date est le lundi de la semaine).
- `semaines/AAAA-MM-JJ-sNN.json` : toutes les données et tous les textes de ce bilan. La clé `sheet` reprend ce qui part aussi dans le Google Sheet de Tempo (mes réponses, le constat, le levier, les engagements, les décisions, le défi).
- `modele.html` : le dessin de l'infographie. On n'y touche pas : on remplit seulement son bloc de données.
- `outils/publier.py` : ajoute une semaine (page, données, liste).

Ce dépôt est public : pas de clé, pas de lien d'accès à Tempo ici, seulement les bilans.

## Pour Claude (ou n'importe quel assistant)

**Relire les bilans d'avant** : lis `https://durdos.github.io/bilans/index.json`, puis le fichier `donnees` des semaines qui comptent (par exemple `https://durdos.github.io/bilans/semaines/2026-12-07-s01.json`). Les engagements de la semaine passée sont dans `decisions` et `defi` du dernier bilan.

**Ajouter le bilan d'une semaine** :
1. Écris le JSON de la semaine au format de l'infographie (copie la forme d'un fichier de `semaines/`), avec en plus la clé `sheet` (le bilan envoyé à Tempo).
2. Depuis la racine du dépôt : `python3 outils/publier.py ma-semaine.json`
3. Commit et push sur `main` : la page est en ligne une minute plus tard.

Sans accès au dépôt : génère les deux fichiers et donne-les à Lucas, qui les dépose depuis GitHub (Add file › Upload files, dans `semaines/`), puis relance l'outil à la prochaine occasion pour mettre la liste à jour.
