"""Tests de la démo graphique Streamlit (src/app.py), avec l'outil de test intégré AppTest."""
import json
from pathlib import Path

from streamlit.testing.v1 import AppTest

RACINE = Path(__file__).parent.parent
APP = str(RACINE / "src" / "app.py")


def _partie(fichier):
    return json.loads((RACINE / "demo" / fichier).read_text(encoding="utf-8"))


def _app(noir="humain", blanc="glouton", n=6):
    """Lance l'app et démarre une partie avec les réglages donnés."""
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    at.sidebar.selectbox(key="choix_noir").set_value(noir)
    at.sidebar.selectbox(key="choix_blanc").set_value(blanc)
    at.sidebar.selectbox(key="choix_n").set_value(n)
    at.sidebar.button(key="nouvelle").click().run()
    return at


def _cases(at):
    return [b for b in at.button if b.key and b.key.startswith("case_")]


def test_demarre_sans_erreur():
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    assert not at.exception
    assert len(_cases(at)) == 36


def test_clic_sur_coup_legal_joue_et_ia_repond():
    at = _app()
    at.button(key="case_8").click().run()  # c2
    assert not at.exception
    assert len(at.session_state["coups"]) == 2
    assert at.session_state["coups"][0] == 8


def test_cases_illegales_desactivees():
    at = _app()
    assert at.button(key="case_0").disabled
    assert not at.button(key="case_8").disabled


def test_humain_doit_passer():
    coups = _partie("partie_sacrifice.json")["coups"]
    assert coups[29] == -1  # au coup 30, Blanc n'a aucun coup légal
    at = _app(noir="glouton", blanc="humain")
    at.session_state["coups"] = coups[:29]
    at.run()
    assert not at.exception
    at.button(key="passer").click().run()
    assert at.session_state["coups"][29] == -1


def test_mcts_appris_en_8x8_affiche_une_erreur():
    at = _app(blanc="mcts_appris", n=8)
    assert not at.exception
    assert len(at.error) == 1


def test_reglages_sans_effet_avant_nouvelle_partie():
    at = _app()
    at.button(key="case_8").click().run()
    at.sidebar.selectbox(key="choix_n").set_value(8).run()
    assert at.session_state["n"] == 6
    assert len(_cases(at)) == 36


def test_fin_de_partie_affiche_verdict():
    p = _partie("partie_secours.json")
    at = _app(noir="glouton", blanc="glouton")
    at.session_state["coups"] = p["coups"]
    at.run()
    assert not at.exception
    assert any("vérificateur" in s.value for s in at.success)
    assert all(b.disabled for b in _cases(at))


def _app_ia(noir="glouton", blanc="aleatoire"):
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    at.sidebar.radio(key="mode").set_value("IA contre IA").run()
    at.sidebar.selectbox(key="ia_noir").set_value(noir)
    at.sidebar.selectbox(key="ia_blanc").set_value(blanc)
    at.sidebar.button(key="nouvelle").click().run()
    return at


def test_ia_contre_ia_attend_le_bouton():
    at = _app_ia()
    assert not at.exception
    assert at.session_state["coups"] == []


def test_ia_contre_ia_coup_par_coup():
    at = _app_ia()
    at.button(key="coup_suivant").click().run()
    at.button(key="coup_suivant").click().run()
    assert len(at.session_state["coups"]) == 2
    assert all(b.disabled for b in _cases(at))  # personne ne joue à la main


def test_ia_contre_ia_va_au_bout():
    at = _app_ia()
    for _ in range(70):
        if not any(b.key == "coup_suivant" and not b.disabled for b in at.button):
            break
        at.button(key="coup_suivant").click().run()
    assert not at.exception
    assert any("vérificateur" in s.value for s in at.success)


def _app_relecture():
    at = AppTest.from_file(APP, default_timeout=30)
    at.run()
    at.sidebar.radio(key="mode").set_value("Partie enregistrée").run()
    return at


def test_relecture_propose_la_partie_des_slides():
    at = _app_relecture()
    assert not at.exception
    assert at.sidebar.selectbox(key="fichier").value == "partie_sacrifice.json"


def test_relecture_affiche_le_commentaire_du_sacrifice():
    at = _app_relecture()
    at.slider(key="position").set_value(21).run()
    assert not at.exception
    assert any("Sacrifice" in i.value for i in at.info)


def test_relecture_boutons_precedent_suivant():
    at = _app_relecture()
    at.button(key="suivant").click().run()
    at.button(key="suivant").click().run()
    at.button(key="precedent").click().run()
    assert at.slider(key="position").value == 1


def test_relecture_fin_validee():
    at = _app_relecture()
    at.slider(key="position").set_value(33).run()
    assert any("23-13" in s.value and "vérificateur" in s.value for s in at.success)


def test_coup_perime_refuse():
    """Un double-clic peut renvoyer un coup déjà joué : il doit être ignoré, pas enregistré."""
    from src.app import ajouter_coup
    coups, infos = [], []
    assert ajouter_coup(coups, infos, 6, 8)          # c2, légal
    assert not ajouter_coup(coups, infos, 6, 8)      # c2 de nouveau : case occupée
    assert not ajouter_coup(coups, infos, 6, -1)     # passe alors que Blanc a des coups
    assert coups == [8] and infos == [""]
