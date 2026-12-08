"""Démo graphique d'Othello dans le navigateur (Streamlit).

Lancement (depuis groupe-G07/) : double-clic sur demo_graphique.bat, ou
    .venv/Scripts/python -m streamlit run src/app.py

La partie est la liste des coups joués, gardée en session ; la position est recalculée à chaque
affichage avec le moteur (aucune règle n'est réécrite ici). Chaque partie finie est validée par
le vérificateur indépendant.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent  # groupe-G07/
sys.path.insert(0, str(RACINE))  # streamlit lance ce fichier comme un script

import streamlit as st

from src.demo import AGENTS, creer_agent
from src.jeu.othello import NOIR, PASSE, etat_initial, nom_case
from src.verification.verificateur import verifier_partie

MODES = ("Jouer contre l'IA", "IA contre IA", "Partie enregistrée")
TEMPS = (0.05, 0.2, 0.5, 1.0)
IAS = tuple(a for a in AGENTS if a != "humain")
DEMOS = RACINE / "demo"
PAUSE = 0.4  # s entre deux coups en lecture automatique
NOMS = {"humain": "Vous", "aleatoire": "Aléatoire", "glouton": "Glouton", "alphabeta": "Alpha-beta",
        "mcts": "MCTS pur", "mcts_pur": "MCTS pur", "mcts_appris": "MCTS appris"}
PION = {1: "⚫", -1: "⚪"}


def etat_depuis_coups(n: int, coups: list[int]):
    etat = etat_initial(n)
    for coup in coups:
        etat = etat.jouer(coup)
    return etat


def demarrer(noir: str, blanc: str, n: int, temps: float, mode: str = MODES[0]) -> None:
    """Nouvelle partie : fige les réglages et crée les agents (pas l'humain, qui joue par clic)."""
    s = st.session_state
    s.update(mode_partie=mode, n=n, noir=noir, blanc=blanc, temps=temps, coups=[], infos=[], erreur=None,
             agents={}, pas=False)
    for couleur, nom in ((NOIR, noir), (-NOIR, blanc)):
        if nom != "humain":
            try:
                s.agents[couleur] = creer_agent(nom, n, temps, RACINE / "data" / "politiques", graine=0)
            except SystemExit as e:  # politique absente ou de mauvaise taille
                s.erreur = str(e)


def nouvelle_partie() -> None:
    s = st.session_state
    n, temps = s.get("choix_n", 6), s.get("choix_temps", 0.5)
    if s.mode == MODES[1]:
        demarrer(s.get("ia_noir", "alphabeta"), s.get("ia_blanc", "mcts_appris"), n, temps, MODES[1])
    elif s.mode == MODES[0]:
        demarrer(s.get("choix_noir", "humain"), s.get("choix_blanc", "alphabeta"), n, temps)


def coup_suivant() -> None:
    st.session_state.pas = True


def ajouter_coup(coups: list[int], infos: list[str], n: int, coup: int, info: str = "") -> bool:
    """Ajoute le coup s'il est légal. Un double-clic peut envoyer un coup périmé : il est ignoré."""
    if coup not in etat_depuis_coups(n, coups).coups_legaux():
        return False
    coups.append(coup)
    infos.append(info)
    return True


def jouer_coup(coup: int, info: str = "") -> None:
    s = st.session_state
    ajouter_coup(s.coups, s.infos, s.n, coup, info)


STYLE = """<style>
[class*="st-key-case_"] button {aspect-ratio: 1 !important; width: 100% !important; padding: 0 !important;
  min-height: 0 !important; background: #2e7d4f !important; border: 1px solid #1d5634 !important;
  border-radius: 6px !important; font-size: 1.9rem !important; line-height: 1 !important; color: #0b2e1a !important;}
[class*="st-key-case_"] button:disabled {opacity: 1 !important; cursor: default !important;}
[class*="st-key-case_"] button:not(:disabled) {background: #3f9a66 !important; color: #d6f0df !important;}
[class*="st-key-case_"] button:not(:disabled):hover {background: #55b07c !important; border-color: #f2c14e !important;}
[class*="st-key-case_"] p {font-size: 1.9rem !important;}
.st-key-plateau, .st-key-plateau [data-testid="stHorizontalBlock"] {gap: 0.35rem !important;}
.st-key-plateau [data-testid="stMarkdownContainer"] p {text-align: center; color: #8a9a90; margin: 0;}
.st-key-plateau button:not(:disabled) p {color: #f2c14e !important;}
MARQUE
</style>"""


def afficher_plateau(etat, jouables: set[int], dernier: int | None) -> None:
    n = etat.n
    marque = f'.st-key-case_{dernier} button {{box-shadow: inset 0 0 0 3px #f2c14e !important;}}' if dernier is not None and dernier >= 0 else ""
    st.markdown(STYLE.replace("MARQUE", marque), unsafe_allow_html=True)
    largeurs = [0.35] + [1] * n
    with st.container(key="plateau"):
        for colonne, lettre in zip(st.columns(largeurs, vertical_alignment="center"), " " + "abcdefgh"[:n]):
            colonne.markdown(lettre)
        for ligne in range(n):
            colonnes = st.columns(largeurs, vertical_alignment="center")
            colonnes[0].markdown(str(ligne + 1))
            for col, colonne in enumerate(colonnes[1:]):
                i = ligne * n + col
                v = etat.plateau[i]
                colonne.button(PION[v] if v else ("·" if i in jouables else " "), key=f"case_{i}",
                               disabled=i not in jouables, on_click=jouer_coup, args=(i,),
                               help=nom_case(i, n), width="stretch")


def afficher_infos(etat, coups: list[int], infos: list[str], noms: dict[int, str]) -> None:
    noirs, blancs = etat.score()
    st.write(f"⚫ **{noms[NOIR]}** contre ⚪ **{noms[-NOIR]}**")
    a, b = st.columns(2)
    a.metric("⚫ Noir", noirs)
    b.metric("⚪ Blanc", blancs)
    if not etat.est_terminal():
        st.write(f"**Trait :** {PION[etat.joueur]} {noms[etat.joueur]}")
    if coups:
        dernier = "passe" if coups[-1] == PASSE else nom_case(coups[-1], etat.n)
        info = infos[-1] if len(infos) == len(coups) and infos[-1] else ""
        st.write(f"**Dernier coup :** {dernier} {info}")
        st.caption("Historique : " + " ".join(
            f"{k}.{'passe' if c == PASSE else nom_case(c, etat.n)}" for k, c in enumerate(coups, start=1)))


def conclure(n: int, coups: list[int], etat) -> None:
    noirs, blancs = etat.score()
    resultat = "match nul" if noirs == blancs else ("Noir gagne" if noirs > blancs else "Blanc gagne")
    erreurs = verifier_partie(n, coups, (noirs, blancs))
    if erreurs:
        st.error(f"Fin de partie : {noirs}-{blancs}, {resultat}. Le vérificateur refuse la partie : " + "; ".join(erreurs))
    else:
        st.success(f"Fin de partie : {noirs}-{blancs}, {resultat}. Partie validée par le vérificateur indépendant.")


def page_partie() -> None:
    s = st.session_state
    noms = {NOIR: NOMS[s.noir], -NOIR: NOMS[s.blanc]}
    etat = etat_depuis_coups(s.n, s.coups)
    finie = etat.est_terminal()
    humain_au_trait = not finie and etat.joueur not in s.agents
    legaux = etat.coups_legaux() if humain_au_trait else []
    jouables = set(legaux) - {PASSE} if not s.erreur else set()

    gauche, droite = st.columns([3, 2], gap="large")
    with gauche:
        afficher_plateau(etat, jouables, s.coups[-1] if s.coups else None)
    with droite:
        if s.erreur:
            st.error(s.erreur)
        afficher_infos(etat, s.coups, s.infos, noms)
        if humain_au_trait and legaux == [PASSE] and not s.erreur:
            st.warning("Aucun coup possible : vous devez passer.")
            st.button("Passer", key="passer", on_click=jouer_coup, args=(PASSE,))
        if finie:
            conclure(s.n, s.coups, etat)

    if s.mode_partie == MODES[1] and not finie and not s.erreur:
        with droite:
            st.button("Coup suivant", key="coup_suivant", on_click=coup_suivant)
            st.checkbox("Lecture automatique", key="auto")
    ia_peut_jouer = s.mode_partie == MODES[0] or s.pas or (s.mode_partie == MODES[1] and s.get("auto", False))
    if not finie and not s.erreur and etat.joueur in s.agents and ia_peut_jouer:
        if s.pas:
            s.pas = False
        elif s.mode_partie == MODES[1]:
            time.sleep(PAUSE)
        with droite, st.spinner(f"{noms[etat.joueur]} réfléchit…"):
            debut = time.perf_counter()
            coup = s.agents[etat.joueur](etat)
            duree = time.perf_counter() - debut
        jouer_coup(coup, f"({noms[etat.joueur]}, {duree:.2f} s)")
        st.rerun()


def deplacer(pas: int, total: int) -> None:
    s = st.session_state
    s.position = min(max(s.position + pas, 0), total)


def page_relecture() -> None:
    """Partie enregistrée (plan B) : aucune recherche, on rejoue les coups du fichier."""
    s = st.session_state
    p = json.loads((DEMOS / s.fichier).read_text(encoding="utf-8"))
    total = len(p["coups"])
    if s.get("position", 0) > total:  # autre fichier, plus court
        s.position = 0
    k = s.get("position", 0)
    coups = p["coups"][:k]
    etat = etat_depuis_coups(p["n"], coups)
    noms = {NOIR: NOMS.get(p["noir"], p["noir"]), -NOIR: NOMS.get(p["blanc"], p["blanc"])}

    gauche, droite = st.columns([3, 2], gap="large")
    with gauche:
        afficher_plateau(etat, set(), coups[-1] if coups else None)
    with droite:
        if p.get("source"):
            st.caption(p["source"])
        st.slider("Coup", 0, total, key="position")
        a, b = st.columns(2)
        a.button("◀", key="precedent", on_click=deplacer, args=(-1, total), width="stretch", help="Coup précédent")
        b.button("▶", key="suivant", on_click=deplacer, args=(1, total), width="stretch", help="Coup suivant")
        moment = p.get("moments", {}).get(str(k))
        if moment:
            st.info(f"**Coup {k}.** {moment}")
        afficher_infos(etat, coups, [], noms)
        if k == total:
            conclure(p["n"], coups, etat)


def main() -> None:
    st.set_page_config(page_title="Othello : self-play et MCTS", page_icon="⚫", layout="wide")
    if "mode_partie" not in st.session_state:
        demarrer("humain", "alphabeta", 6, 0.5)
    with st.sidebar:
        st.header("Othello")
        st.radio("Mode", MODES, key="mode", on_change=nouvelle_partie)
        if st.session_state.mode == MODES[2]:
            fichiers = sorted(f.name for f in DEMOS.glob("*.json"))
            st.selectbox("Partie", fichiers, index=fichiers.index("partie_sacrifice.json"), key="fichier",
                         on_change=lambda: st.session_state.update(position=0))
        elif st.session_state.mode == MODES[1]:
            st.selectbox("Noir", IAS, index=IAS.index("alphabeta"), key="ia_noir", format_func=NOMS.get)
            st.selectbox("Blanc", IAS, index=IAS.index("mcts_appris"), key="ia_blanc", format_func=NOMS.get)
        else:
            st.selectbox("Noir", AGENTS, index=AGENTS.index("humain"), key="choix_noir", format_func=NOMS.get)
            st.selectbox("Blanc", AGENTS, index=AGENTS.index("alphabeta"), key="choix_blanc", format_func=NOMS.get)
        if st.session_state.mode != MODES[2]:
            st.selectbox("Taille du plateau", (6, 8), key="choix_n", format_func=lambda n: f"{n}×{n}")
            st.select_slider("Temps par coup des IA", TEMPS, value=0.5, key="choix_temps",
                             format_func=lambda t: f"{t:g} s")
            st.button("Nouvelle partie", key="nouvelle", on_click=nouvelle_partie, type="primary")
            st.caption("Les réglages s'appliquent à la prochaine partie. Le MCTS appris n'existe qu'en 6×6.")
    st.title("Othello : self-play et MCTS")
    if st.session_state.mode == MODES[2]:
        page_relecture()
    else:
        page_partie()


if __name__ == "__main__":  # lancé par streamlit ; importable par les tests
    main()
