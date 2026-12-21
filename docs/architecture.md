# Rapport d’architecture du projet HearMe

## 1. Vue d’ensemble

HearMe est une application web construite avec Streamlit. Elle permet à un utilisateur de créer un compte, de choisir une voix, puis de signer des lettres de l’alphabet ASL devant une caméra. La vidéo est traitée en continu par MediaPipe et un modèle scikit-learn pré-entraîné. Les lettres reconnues sont assemblées en texte, puis l’utilisateur peut demander leur lecture audio avec Edge TTS.

Le projet comporte deux couches :

- **Application intégrée** : `main.py`, `views/` et `core/`. C’est le parcours Streamlit utilisé par l’application.
- **Code de démonstration et outils de développement** : `model/` et `scripts/`. Ils servent à comprendre le modèle, à éventuellement le réentraîner et à vérifier la reconnaissance indépendamment de l’interface.

Le parcours principal est :

```text
main.py
  ├─ views/login.py ── core/auth.py ── core/database.py ── SQLite
  └─ après connexion : accueil.py / voix.py / camera.py
                                      │
                           core/video.py (flux caméra)
                                      │
                       core/recognition.py + model.p
                                      │
                 texte signé ── core/tts.py ── Edge TTS
```

## 2. Structure des fichiers

### Racine

| Fichier | Rôle |
|---|---|
| `main.py` | Point d’entrée Streamlit. Configure la page, initialise la base, crée l’état de session et choisit la navigation selon que l’utilisateur est connecté. Le bouton de déconnexion remet `st.session_state.user` à `None`. |
| `README.md` | Fichier présent mais actuellement vide ; il ne donne pas encore d’instructions de lancement. |
| `requirements.txt` | Versions épinglées des dépendances Python. Les principales sont Streamlit, `streamlit-webrtc`, OpenCV, MediaPipe, NumPy, scikit-learn, SQLite (module standard), bcrypt et edge-tts. |
| `.gitignore` | Exclut notamment l’environnement virtuel, les caches Python, les fichiers `.db` et `.env`. |

### `views/` — pages de l’interface

| Fichier | Rôle |
|---|---|
| `views/login.py` | Affiche les formulaires d’inscription et de connexion. Délègue la vérification à `core.auth`, puis place l’utilisateur connecté dans l’état de session Streamlit. |
| `views/accueil.py` | Page d’accueil personnalisée avec l’adresse e-mail et les indications de navigation. |
| `views/voix.py` | Permet de sélectionner la voix féminine ou masculine et d’enregistrer ce choix dans SQLite. |
| `views/camera.py` | Démarre le flux WebRTC, expose les réglages de langue et d’espace automatique, affiche la lettre et le texte reconnus, et propose de corriger le texte. Le bouton de confirmation demande la synthèse vocale puis affiche le MP3. |

### `core/` — logique réutilisable

| Fichier | Rôle |
|---|---|
| `core/__init__.py` | Rend `core` importable comme paquet Python ; aucun comportement supplémentaire. |
| `core/database.py` | Gère SQLite. La base est créée sous `data/hearme.db` à la racine du projet. Le module initialise `users`, crée des comptes, recherche un compte par e-mail et met à jour la préférence de voix. |
| `core/auth.py` | Valide le format de l’e-mail et les limites du mot de passe, hache les mots de passe avec bcrypt à l’inscription et les vérifie à la connexion. Retourne un dictionnaire utilisateur sans exposer le hash au reste de l’application. |
| `core/voices.py` | Centralise les libellés des voix, les langues prises en charge (français et anglais), les noms de voix Edge et la voix par défaut. |
| `core/tts.py` | Appelle `edge-tts` de façon asynchrone en interne et renvoie les octets MP3 à la page caméra. L’accès au service nécessite une connexion Internet. |
| `core/recognition.py` | Charge `model/assets/model.p`, détecte les mains avec MediaPipe et prépare les coordonnées des 21 repères. Une seule main produit 42 valeurs normalisées envoyées au classifieur. Fournit aussi le cadre, les repères et la lettre à dessiner sur l’image. |
| `core/video.py` | `SignProcessor` est le processeur du flux `streamlit-webrtc`. Il appelle le reconnaisseur pour chaque image, valide une lettre tenue une seconde, accumule jusqu’à 200 caractères, ajoute éventuellement un espace après une absence de main et expose les commandes de modification du texte. Un verrou protège les données partagées entre le flux vidéo et l’interface. |

### `model/` — modèle ASL et scripts d’origine

| Fichier | Rôle |
|---|---|
| `model/assets/model.p` | Modèle sérialisé utilisé actuellement par `core/recognition.py`. C’est un artefact binaire ; il ne se lit pas comme du code source. |
| `model/assets/IMG_3358.gif` | Animation de démonstration référencée dans le README du sous-projet. |
| `model/app.py` | Démonstration autonome OpenCV : lit la webcam, prédit et affiche les lettres dans une fenêtre de bureau. Elle n’est pas appelée par Streamlit ; l’application utilise plutôt `core/recognition.py` et `core/video.py`. |
| `model/getModel.py` | Script de collecte d’images par lettre, extraction des repères MediaPipe, entraînement d’un `RandomForestClassifier`, calcul d’une précision de validation et sauvegarde du modèle. Il attend une webcam et une structure de données locale. |
| `model/README.md` | Documentation du projet de reconnaissance ASL d’origine, avec commandes de démonstration et d’entraînement. |
| `model/LICENSE` | Licence du code et/ou des éléments du sous-projet modèle ; à consulter avant redistribution de ces éléments. |
| `model/.gitignore` | Règles Git propres au sous-projet, notamment pour ses données d’entraînement et ses fichiers IDE. |
| `model/.gitattributes` | Demande à Git de normaliser les fins de ligne des fichiers texte. |

### `scripts/` — aides de développement

| Fichier | Rôle |
|---|---|
| `scripts/snapshot.py` | Capture une image de la webcam après quelques secondes et l’enregistre dans un fichier dont le nom peut être passé en argument. |
| `scripts/test_recognition.py` | Prend un chemin d’image en argument, applique `LetterRecognizer` et affiche le nombre de mains, la lettre et le cadre détectés. |
| `scripts/quick_test.py` | Test interactif de reconnaissance depuis la webcam : l’utilisateur indique la lettre attendue, le script prend une image après un délai, puis compare la prédiction. |

### `docs/` — notes de projet

| Fichier | Rôle |
|---|---|
| `docs/journal/2026-11-24.md` | Journal des premières étapes : choix techniques, reconnaissance, limites connues et tâches prévues. |
| `docs/journal/2026-11-25.md` | Journal d’avancement des comptes, de la voix, de la caméra et des corrections réalisées. |
| `docs/architecture.md` | Présent rapport d’architecture. |

## 3. Flux fonctionnel détaillé

1. **Démarrage** : `main.py` exécute `database.init_db()`, puis affiche uniquement la page de connexion tant qu’aucun utilisateur n’est présent en session.
2. **Inscription / connexion** : `views/login.py` recueille les informations et appelle `core/auth.py`. Celui-ci valide les entrées et s’appuie sur `core/database.py` pour lire ou écrire dans SQLite.
3. **Préférence vocale** : `views/voix.py` choisit un genre de voix. La valeur est enregistrée dans la table `users`, puis mise à jour dans la session courante.
4. **Reconnaissance** : `views/camera.py` démarre `streamlit-webrtc`. Son processeur `core/video.py` reçoit les images, et `core/recognition.py` en déduit une lettre à l’aide des repères MediaPipe et du modèle sérialisé.
5. **Construction du texte** : une lettre est ajoutée après avoir été stable pendant environ une seconde. Le texte peut être corrigé, effacé ou séparé par un espace manuel ou automatique.
6. **Lecture** : sur confirmation, la page demande à `core/tts.py` de produire un MP3 dans la langue sélectionnée, en utilisant la préférence de voix de l’utilisateur, puis le lit dans le navigateur.

## 4. Données et dépendances externes

- Les comptes et la préférence vocale sont stockés dans `data/hearme.db`, créée à la première initialisation. Les mots de passe sont stockés sous forme de hash bcrypt.
- Le modèle est chargé depuis `model/assets/model.p` au démarrage du processeur caméra.
- La webcam est accessible via le navigateur et `streamlit-webrtc` ; la configuration ICE mentionne un serveur STUN public Google.
- La synthèse vocale utilise un service réseau Edge TTS. Une panne réseau ou un service indisponible empêche la génération audio.
- Les dépendances et versions attendues sont listées dans `requirements.txt`.

## 5. Limites et points d’attention observés dans le code

- La reconnaissance est conçue pour l’alphabet manuel **ASL** (langue des signes américaine), et non pour la langue des signes marocaine ou une langue des signes francophone. Les journaux signalent aussi des limites pour les lettres qui reposent sur le mouvement, telles que J et Z.
- Le classifieur attend une seule main et exactement 42 coordonnées. Si plusieurs mains sont détectées, le cadre peut être affiché mais aucune lettre n’est prédite.
- Le script `model/getModel.py` documente une chaîne d’entraînement, mais les répertoires de données et la sortie `assets/data.pickle` doivent exister ou être créés comme attendu avant l’exécution ; ce script n’est pas nécessaire au fonctionnement normal de l’application.
- `model/app.py` est une démo indépendante et ne constitue pas le point d’entrée de l’application Streamlit.
- `README.md` à la racine étant vide, les instructions d’installation et de lancement restent à ajouter. Le lancement attendu est `streamlit run main.py` après installation des dépendances.
