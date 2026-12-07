# Installation, exécution et reproduction

Toutes les commandes ci-dessous partent de `groupe-constrainai/`, sauf indication contraire. Aucun chemin personnel n’est requis. Les archives embarquées permettent une démonstration sans serveur et sans téléchargement de modèle. L’installation des dépendances nécessite initialement Internet ; le fonctionnement hors ligne désigne l’analyse et la consultation après installation.

## 1. Python et dépendances

Environnement vérifié : Python 3.10.13 sur macOS. Installer Python 3.10 avec l’outil adapté à son système, puis :

```sh
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip check
```

Sous Windows, activer `.venv\Scripts\activate` dans un terminal approprié. Les dix dépendances directes sont épinglées dans `requirements.txt`. Les dépendances transitives ne sont pas verrouillées : leurs mises à jour peuvent modifier l’environnement. Une installation séparée des dépendances et la suite de tests ont été vérifiées ; cela ne constitue pas un essai sur tous les systèmes.

## 2. Vérifier et consulter sans LLM

```sh
python -m pytest -q
python -m src.benchmark
python -m src.benchmark --history
python -m src.benchmark --history --output outputs/analyse_reproduction
python -m jupyter nbconvert --to notebook --execute   --ExecutePreprocessor.timeout=300 --inplace notebooks/benchmark_analysis.ipynb
python -m streamlit run src/app.py --server.address 127.0.0.1 --server.port 8501
```

Le dossier d’export doit être nouveau ; changer son nom s’il existe. La sélection finale reste T1 Full V3, T2 Full V3, T3 Full V1. Le notebook régénère les figures dérivées dans `reports/figures/`, sans toucher aux expériences. Pour une consultation interactive du notebook : `python -m jupyter notebook notebooks/benchmark_analysis.ipynb`.

Ouvrir http://127.0.0.1:8501. Le plan B de soutenance est la consultation des archives, de leurs tentatives et des graphiques ; aucun bouton de génération n’est nécessaire. Voir [DEMO_SCRIPT.md](DEMO_SCRIPT.md).

## 3. Configuration locale facultative

Copier `.env.example` en `.env` **uniquement si `.env` n’existe pas déjà**, puis renseigner localement :

```dotenv
LLM_BASE_URL=http://127.0.0.1:8080/v1
LLM_MODEL=qwen2.5-1.5b-instruct
LLM_API_KEY=
LLM_TIMEOUT=120
LLM_MAX_TOKENS=512
LLM_TEMPERATURE=0
LLM_SEED=42
MAX_RETRIES=3
Z3_TIMEOUT_MS=5000
```

`.env` reste ignoré par Git. Ne pas y copier de secret dans un document ni le publier. L’exemple suivi `.env.example` demeure sans valeurs, conformément à la charte amont. L’adresse et le modèle vides utilisent les valeurs locales ci-dessus ; les autres champs vides gardent également leurs valeurs par défaut. Le délai Z3 de 5 000 ms doit être indiqué explicitement pour retrouver les campagnes T3 (la valeur par défaut du validateur est de 2 000 ms). Aucun fichier expérimental archivé n’a été modifié.

## 4. llama.cpp et modèle — uniquement pour une démonstration générative future

Ces étapes ne sont pas nécessaires à l’analyse hors ligne. Les commandes suivantes sont des instructions d’installation, **pas une reconstitution certifiée de la commande historique**. Prérequis : Git, CMake, compilateur C/C++ et outils de développement du système (sur Mac, outils de ligne de commande Xcode). Suivre les [instructions officielles de compilation](https://github.com/ggml-org/llama.cpp/blob/171527522610996f5f0acf12334e185156ca8f44/docs/build.md).

Le build archivé est `b12774-171527522`. Le préfixe correspond au commit `171527522610996f5f0acf12334e185156ca8f44`. Pour compiler cette révision dans un répertoire temporaire, hors du dossier soumis :

```sh
INSTALL_DIR=$(mktemp -d)
git clone https://github.com/ggml-org/llama.cpp.git "$INSTALL_DIR/llama.cpp"
git -C "$INSTALL_DIR/llama.cpp" checkout 171527522610996f5f0acf12334e185156ca8f44
cmake -S "$INSTALL_DIR/llama.cpp" -B "$INSTALL_DIR/llama.cpp/build"
cmake --build "$INSTALL_DIR/llama.cpp/build" --config Release --target llama-server -j 4
```

Cette commande concerne une copie externe de llama.cpp, **pas la branche du projet**. Les options de compilation et le binaire Homebrew historique ne sont pas entièrement archivés : le même commit ne garantit pas des temps identiques.

Le [dépôt officiel Qwen GGUF](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) propose `qwen2.5-1.5b-instruct-q4_k_m.gguf`, sous Apache-2.0. La révision suivante a été vérifiée auprès de la source officielle le 6 décembre 2026 ; **elle n’est pas démontrée comme étant la révision des poids employés historiquement** :

```sh
mkdir -p models
curl -fL --output models/qwen2.5-1.5b-instruct-q4_k_m.gguf   https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/91cad51170dc346986eccefdc2dd33a9da36ead9/qwen2.5-1.5b-instruct-q4_k_m.gguf
shasum -a 256 models/qwen2.5-1.5b-instruct-q4_k_m.gguf
```

Conserver l’empreinte obtenue pour toute utilisation future. **Aucune empreinte historique des poids n’est disponible** ; ne pas la déduire du nom du fichier. Les poids sont ignorés et ne doivent pas être publiés dans la PR. Prévoir plusieurs gigaoctets libres pour les outils et le modèle.

Lancement indicatif depuis le dossier du groupe, dans le terminal qui définit `INSTALL_DIR` :

```sh
"$INSTALL_DIR/llama.cpp/build/bin/llama-server"   --model models/qwen2.5-1.5b-instruct-q4_k_m.gguf   --alias qwen2.5-1.5b-instruct --host 127.0.0.1 --port 8080   --ctx-size 16384 --parallel 4
```

Les propriétés historiques décrivent quatre emplacements de 4 096 tokens. Cette proposition de démarrage respecte cette configuration, mais la commande originale n’a pas été conservée. Vérifier les propriétés effectivement exposées, sans génération :

```sh
curl -f http://127.0.0.1:8080/health
curl -f http://127.0.0.1:8080/v1/models
curl -f http://127.0.0.1:8080/props
```

Le modèle demandé par le client doit correspondre à l’alias. Les paramètres de génération sont transmis dans les requêtes clientes. Le bouton de vérification du serveur dans l’interface ne fait que ces contrôles ; les boutons de génération, eux, déclenchent un appel réel. Ne pas confondre un diagnostic serveur avec une expérience.

## 5. Paramètres historiques explicites — notamment T2

Température **0**, graine **42**, maximum **512 tokens**, délai client **120 s**, M4 **trois tentatives au total** (une initiale et au plus deux nouvelles). Le nom technique `MAX_RETRIES` ne signifie donc pas trois appels supplémentaires. Modèle : Qwen2.5-1.5B-Instruct Q4_K_M, alias `qwen2.5-1.5b-instruct`.

Le runner T2 historique n’impose pas tous ces paramètres. Pour une reproduction future autorisée, les transmettre explicitement au processus, sans modifier rétroactivement les copies archivées ni dépendre du contenu d’un `.env` local :

```sh
LLM_BASE_URL=http://127.0.0.1:8080/v1 LLM_MODEL=qwen2.5-1.5b-instruct LLM_TEMPERATURE=0 LLM_SEED=42 LLM_MAX_TOKENS=512 LLM_TIMEOUT=120 MAX_RETRIES=3 python -m src.check_dsl_live --suite smoke

LLM_BASE_URL=http://127.0.0.1:8080/v1 LLM_MODEL=qwen2.5-1.5b-instruct LLM_TEMPERATURE=0 LLM_SEED=42 LLM_MAX_TOKENS=512 LLM_TIMEOUT=120 MAX_RETRIES=3 python -m src.check_dsl_live --suite full
```

**Ces deux commandes génèrent réellement et ne doivent pas être lancées pour vérifier la livraison actuelle.** Aucune nouvelle expérience n’est requise ni autorisée par la finalisation. Les runners T1 et T3 sont documentés dans [TASK_JSON.md](TASK_JSON.md) et [Z3.md](Z3.md). Les copies de sources, prompts, paramètres et rapports historiques restent la référence de ce qui a réellement été exécuté ; le correctif courant des variables vides est limité au client actif.

## 6. Dépannage

- Archives absentes ou empreintes incohérentes : restaurer la copie publiée du dépôt, ne pas recréer ni corriger les mesures à la main.
- Dossier d’export déjà présent : choisir un nouveau nom, ne pas supprimer automatiquement les expériences.
- Serveur indisponible : utiliser Expérimentations et Analyse comparative ; aucune connexion au modèle n’est nécessaire.
- Alias ou contexte différent : vérifier `/v1/models` et `/props` avant toute démonstration générative ; ne pas présenter cette dernière comme une reproduction historique.
- Les menus internes de Jupyter/Streamlit peuvent dépendre de leur propre langue .
