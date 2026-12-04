# Othello — Self-play et MCTS

## Groupe

G07 (membre unique).

| Membre | Contribution principale |
|---|---|
| @Shinigamy12 | Ensemble du projet |

## Sujet

- **Identifiant du catalogue :** A3 — Self-play et MCTS : apprendre un jeu de plateau par auto-affrontement (jeu choisi : Othello)
- **Problématique :** à compléter
- **MVP :** à compléter

## Architecture

```text
src/
├── jeu/            # règles et déroulement d'une partie
│   ├── othello.py      moteur : état immuable, coups légaux, passe, fin, score
│   └── partie.py       interface Agent et boucle jouer_partie
├── agents/         # un fichier par famille d'agents
│   ├── baselines.py    aléatoire, glouton
│   └── alphabeta.py    negamax alpha-beta + évaluation heuristique
├── verification/   # contrôle indépendant (n'importe pas le moteur)
│   └── verificateur.py
└── experiences/    # scripts de mesure reproductibles
    └── bench_alphabeta.py
tests/              # pytest, un fichier par module
```

Les imports partent de la racine du projet (`from src.jeu.othello import ...`) ; les scripts se lancent depuis `groupe-G07/` avec `python -m src.experiences.<script>`.

## Installation

Python 3.14, depuis le dossier `groupe-G07/` :

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt   # Windows ; sous Linux/macOS : .venv/bin/python
```

Le projet n'utilise aucun service externe : pas de `.env` nécessaire.

## Utilisation

```bash
# Commande de lancement à compléter
```

## Tests

```bash
.venv/Scripts/python -m pytest -q
```

Couvert aujourd'hui (38 tests) : position initiale, retournements multi-directions, coups illégaux, passe obligatoire et passe interdite, fin de partie et match nul, et 430 parties aléatoires (4×4, 6×6, 8×8) rejouées par le **vérificateur indépendant** (`src/verification/verificateur.py`, écrit sans importer le moteur) qui doit être d'accord avec le moteur sur chaque coup et sur le score final. Le vérificateur est lui-même testé sur des parties falsifiées (coup illégal, passe injustifiée, mauvais score, partie inachevée).

## Résultats et évaluation

### Alpha-beta (référence)

Reproduire : `.venv/Scripts/python -m src.experiences.bench_alphabeta --parties 100` (graines fixées, chaque partie validée par le vérificateur).

Taux de victoire en 6×6, 100 parties par ligne, couleurs alternées (nul = ½ point) :

| Agent | vs aléatoire | vs glouton | temps moyen / partie |
|---|---|---|---|
| alpha-beta p=1 | 90 % | 79 % | 0,01 s |
| alpha-beta p=2 | 96 % | 90 % | 0,02 s |
| alpha-beta p=3 | 93 % | 94 % | 0,07 s |
| glouton (repère) | 66 % | – | – |

Nœuds visités, somme sur 10 positions aléatoires (mêmes positions pour les trois variantes) :

| Plateau | Profondeur | Sans élagage | Élagage | Élagage + tri | Gain total |
|---|---|---|---|---|---|
| 6×6 | 2 | 529 | 297 | 267 | ×2,0 |
| 6×6 | 3 | 3 857 | 1 431 | 1 214 | ×3,2 |
| 6×6 | 4 | 28 631 | 4 770 | 3 826 | ×7,5 |
| 8×8 | 2 | 1 145 | 618 | 454 | ×2,5 |
| 8×8 | 3 | 11 060 | 3 390 | 1 876 | ×5,9 |
| 8×8 | 4 | 145 285 | 21 517 | 9 155 | ×15,9 |

Lecture : l'élagage ne change jamais la valeur trouvée (vérifié par les tests) et son gain croît avec la profondeur ; le tri « coins d'abord » double encore le gain en 8×8. Contre l'aléatoire, p=3 n'est pas meilleur que p=2 (93 % contre 96 %, écart dans le bruit de 100 parties) : un adversaire aléatoire ne joue pas les réponses que la recherche anticipe. Contre le glouton, la force croît bien avec la profondeur.

## Limites et plan B

Documentez les limites connues, le coût, les dépendances externes et le mode de démonstration de secours.

## Répartition du travail

Expliquez la contribution de chaque membre et le mode de collaboration.

## Licence et références

Listez les licences du code, des modèles et des données, puis les ressources utilisées.
