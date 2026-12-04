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
│   ├── alphabeta.py    negamax alpha-beta + évaluation heuristique
│   ├── mcts.py         MCTS UCT pur (rollouts aléatoires)
│   └── mcts_politique.py  MCTS guidé par la politique apprise (expansion + rollouts)
├── apprentissage/  # self-play
│   ├── politique.py    softmax linéaire (classe de symétrie de la case + pions retournés)
│   └── selfplay.py     boucle génération -> vérification -> entraînement -> sauvegarde
├── verification/   # contrôle indépendant (n'importe pas le moteur)
│   └── verificateur.py
└── experiences/    # scripts de mesure reproductibles
    ├── bench_alphabeta.py
    ├── bench_mcts.py
    └── bench_selfplay.py
tests/              # pytest, un fichier par module
data/politiques/    # politiques gen_k.npz + journal.json (générés, non commités)
```

Les imports partent de la racine du projet (`from src.jeu.othello import ...`) ; les scripts se lancent depuis `groupe-G07/` avec `python -m src.<dossier>.<script>`.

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

Couvert aujourd'hui (56 tests) : position initiale, retournements multi-directions, coups illégaux, passe obligatoire et passe interdite, fin de partie et match nul, et 430 parties aléatoires (4×4, 6×6, 8×8) rejouées par le **vérificateur indépendant** (`src/verification/verificateur.py`, écrit sans importer le moteur) qui doit être d'accord avec le moteur sur chaque coup et sur le score final. Le vérificateur est lui-même testé sur des parties falsifiées (coup illégal, passe injustifiée, mauvais score, partie inachevée).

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

### MCTS UCT pur

Reproduire : `.venv/Scripts/python -m src.experiences.bench_mcts --parties 40` (une graine par partie, chaque partie validée par le vérificateur ; ~10 min).

Taux de victoire en 6×6, 40 parties par case, couleurs alternées (nul = ½ point) :

| Itérations / coup | vs aléatoire | vs glouton | vs alpha-beta p=2 | temps moyen / partie |
|---|---|---|---|---|
| 50 | 96 % | 92 % | 30 % | 0,2 s |
| 200 | 100 % | 100 % | 57 % | 0,6 s |
| 800 | 100 % | 100 % | 65 % | 2,2 s |

Effet de la constante d'exploration `c` (200 itérations, vs glouton) : 100 %, 99 %, 100 %, 100 % pour c = 0,25 / 0,7 / 1,41 / 2,5.

Lecture : sans aucune connaissance d'Othello, le MCTS dépasse le glouton dès 200 itérations et prend le dessus sur alpha-beta p=2 entre 200 et 800 itérations — mais en coûtant environ 100 fois plus de temps par partie (2,2 s contre 0,02 s). La comparaison à temps égal est faite à l'étape 5. La mesure de `c` contre le glouton est saturée (le glouton est trop faible pour départager les valeurs) : elle ne permet pas de conclure, il faudra la refaire contre un adversaire plus fort.

### MCTS guidé par une politique apprise en self-play

Reproduire (~5 min puis ~9 min) :

```bash
.venv/Scripts/python -m src.apprentissage.selfplay --generations 4 --parties 40 --iterations 200
.venv/Scripts/python -m src.experiences.bench_selfplay --parties 40
```

Entraînement : 4 générations de 40 parties de self-play en 6×6 (200 itérations par coup), soit environ 1 190 positions par génération. Aucune partie n'a été rejetée par le vérificateur. Taux de victoire à budget d'itérations égal (200), 40 parties par case :

| Génération | vs MCTS pur | vs génération précédente | temps moyen / partie |
|---|---|---|---|
| 1 | 51 % | 68 % | 1,3 s |
| 2 | 81 % | 59 % | 1,3 s |
| 3 | 60 % | 51 % | 1,3 s |
| 4 | 64 % | 42 % | 1,4 s |

Contre alpha-beta p=2 : génération 4 64 %, MCTS pur 57 % (même protocole).

Poids appris par la génération 4, par type de case (vu depuis le coin a1), comparés à la table écrite à la main pour alpha-beta :

| Case | a1 (coin) | b1 (case C) | b2 (case X) | c1 (bord) | c2 (intérieur) | pions retournés |
|---|---|---|---|---|---|---|
| Poids appris | +0,74 | −0,43 | −0,32 | −0,08 | +0,09 | +0,24 |
| Table alpha-beta | +100 | −20 | −50 | +10 | +1 | – |

c3 est une case du carré central, occupée dès le départ : elle n'est jamais jouable, et son poids reste à 0.

Pourquoi une température τ = 0,25 : avec des rollouts aléatoires, les visites à la racine sont presque uniformes, et une politique qui les imite telles quelles n'apprend presque rien (essai initial : perte 1,673 → 1,670). La cible est donc visites^(1/τ), renormalisée, comme le τ d'AlphaZero. C'est un choix de réglage, modifiable avec `--temperature`.

Lecture :

- **L'agent retrouve seul les règles de base d'Othello.** Il valorise le coin et pénalise les cases C et X adjacentes. C'est le même signe que la table écrite à la main, mais l'ordre entre C et X diffère : la politique craint plus la case C que la case X.
- **Le gain sur le MCTS pur est réel mais modeste** : 51 à 81 % selon la génération (moyenne ≈ 64 %), et 64 % contre 57 % face à alpha-beta p=2. Ce gain coûte environ 2× plus de temps par partie (1,3 s contre 0,6 s), parce que la politique est évaluée à chaque coup des rollouts. À temps égal, la comparaison reste à faire (étape 5).
- **L'apprentissage plafonne dès la génération 1.** Les poids bougent peu ensuite, la perte ne baisse plus (1,59 → 1,59), et gen k contre gen k-1 tend vers 50 % (68, 59, 51, 42 %). Avec 7 paramètres, la politique a vite appris tout ce qu'elle peut représenter.
- **Bruit** : avec 40 parties, l'intervalle de confiance à 95 % est d'environ ±15 points. Le pic à 81 % (génération 2) et le 42 % (génération 4) ne sont donc pas des écarts significatifs. Seule la tendance « mieux que le MCTS pur » est solide sur l'ensemble des 160 parties.

## Limites et plan B

Documentez les limites connues, le coût, les dépendances externes et le mode de démonstration de secours.

## Répartition du travail

Expliquez la contribution de chaque membre et le mode de collaboration.

## Licence et références

Listez les licences du code, des modèles et des données, puis les ressources utilisées.
