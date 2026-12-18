# Disponibilités JDR

Planificateur de parties de jeu de rôle pour un groupe d'amis. Chaque joueur saisit ses disponibilités, on déclare les campagnes (tables), et l'optimiseur propose un planning sans conflit, modifiable à la main.

## Fonctionnalités

- **Disponibilités** : grille semaine par joueur (après-midi / soir 21h). Trois états : indispo, possible, préféré (★).
- **Campagnes** : joueurs de la table, nombre de séances par semaine, **MJ** (affiché en couleur dans le planning) et **créneau habituel** de chaque séance.
- **Planning automatique** : aucune personne à deux tables en même temps, créneaux préférés et soirées favorisés, pas deux séances le même jour pour un même joueur si possible.
- **Retour au créneau habituel** : si un joueur est absent, la séance est décalée. Dès que tout le monde est de nouveau dispo, elle revient à son créneau habituel.
- **Déplacement manuel** d'une séance : valable seulement le temps de la page, jamais enregistré. Le bouton « Recalculer sans mes déplacements manuels » les annule.
- **Séance impossible** : l'app indique les créneaux « presque possibles » (par exemple « Sam indispo »).
- **Partage** : export / import de l'état en JSON (sauvegarde).

## Technologies

- Backend : Python, Flask, SQLite
- Optimiseur : `optimizer.py` (recherche avec élagage, sans dépendance)
- Frontend : une page statique `static/index.html`, sans build

## Structure

```
app.py                  serveur Flask et API
optimizer.py            algorithme de planification
static/index.html       interface
tests/                  tests de l'optimiseur
requirements.txt        dépendances
jdr.db                  base SQLite (créée au lancement, non versionnée)
```

## Lancer en local

Windows (PowerShell), une commande à la fois :

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

macOS / Linux :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Ouvrir ensuite http://127.0.0.1:5000

Lance toujours le serveur depuis le dossier du projet : la base `jdr.db` y est créée. Lancé depuis un autre dossier, il en créerait une nouvelle, vide.

## Tests

```bash
pip install pytest
python -m pytest
```

## Données

L'état du groupe (joueurs, dispos, campagnes) est un seul document JSON stocké dans `jdr.db`. Modifier le code ne touche pas aux données. Pour sauvegarder : copier `jdr.db` ou utiliser l'onglet **Partage → Exporter**.

## Déploiement (exemple : Render)

1. Créer un « Web Service » relié au dépôt GitHub.
2. Build : `pip install -r requirements.txt`. Start : `gunicorn app:app`.
3. Les disques des offres gratuites sont effacés régulièrement : ajouter un disque persistant et définir `DB_PATH=/chemin/du/disque/jdr.db`, ou passer à PostgreSQL.

## Limites connues

- Pas de comptes : toute personne qui a l'adresse peut modifier les données.
- L'état est enregistré en entier : si deux personnes modifient en même temps, la dernière sauvegarde écrase l'autre.
- Les dispos décrivent une semaine type, pas une semaine précise.

## Idées d'amélioration

- Dispos par semaine précise (exceptions ponctuelles)
- Créneaux horaires personnalisables
- Connexion par joueur ou mot de passe de groupe
- Sauvegarde champ par champ
- Export iCalendar du planning