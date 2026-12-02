"""Agents de base (baselines) et boucle de partie.

Interface commune : un agent est un appelable `agent(etat) -> coup`, où `coup` fait partie
de `etat.coups_legaux()`. Les agents qui ont un budget (profondeur, itérations, temps)
le reçoivent à la construction, pas à chaque appel.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Callable

from othello import Etat, etat_initial

Agent = Callable[[Etat], int]


def agent_aleatoire(graine: int | None = None) -> Agent:
    """Joue un coup légal au hasard (uniforme)."""
    rng = random.Random(graine)

    def jouer(etat: Etat) -> int:
        return rng.choice(etat.coups_legaux())

    jouer.__name__ = "aleatoire"
    return jouer


def agent_glouton(graine: int | None = None) -> Agent:
    """Joue le coup qui retourne le plus de pions ; égalités départagées au hasard."""
    rng = random.Random(graine)

    def jouer(etat: Etat) -> int:
        coups = etat.coups_legaux()
        meilleur = max(etat.nb_retournes(c) for c in coups)
        return rng.choice([c for c in coups if etat.nb_retournes(c) == meilleur])

    jouer.__name__ = "glouton"
    return jouer


@dataclass
class Partie:
    n: int
    coups: list[int]
    score: tuple[int, int]  # (noirs, blancs)
    gagnant: int            # NOIR, BLANC ou 0


def jouer_partie(agent_noir: Agent, agent_blanc: Agent, n: int = 8) -> Partie:
    """Fait jouer deux agents jusqu'à la fin et renvoie l'enregistrement de la partie.

    Lève ValueError si un agent propose un coup illégal (Etat.jouer le refuse)."""
    etat = etat_initial(n)
    coups: list[int] = []
    while not etat.est_terminal():
        agent = agent_noir if etat.joueur == 1 else agent_blanc
        coup = agent(etat)
        etat = etat.jouer(coup)
        coups.append(coup)
    return Partie(n, coups, etat.score(), etat.gagnant())
