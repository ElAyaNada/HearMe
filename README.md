# HearMe

HearMe est une application web qui reconnaît des lettres de l’alphabet manuel ASL signées devant une caméra, les assemble en texte et peut lire le texte obtenu à voix haute.

## Problématique

Les personnes qui communiquent par signes peuvent rencontrer des difficultés à échanger avec des interlocuteurs qui ne connaissent pas la langue des signes. HearMe explore une aide à la communication : transformer des gestes de lettres en texte lisible, puis en parole.

Le projet est un prototype de reconnaissance de **lettres isolées de l’alphabet ASL**. Il ne traduit pas des phrases complètes, ne reconnaît pas les mouvements continus et n’est pas un système de langue des signes marocaine ou française.

## Objectifs

- Proposer une interface accessible depuis un navigateur.
- Reconnaître les lettres ASL à partir du flux de la webcam.
- Permettre à l’utilisateur de composer et corriger un texte.
- Lire le texte en français ou en anglais avec une voix sélectionnable.
- Fournir un parcours utilisateur simple avec création de compte et connexion.

## Fonctionnalités

- **Inscription et connexion** : validation de l’adresse e-mail et du mot de passe ; les mots de passe sont stockés sous forme de hash bcrypt.
- **Choix de voix** : préférence féminine ou masculine enregistrée avec le compte.
- **Reconnaissance par webcam** : détection de la main et prédiction de lettres ASL.
- **Composition du texte** : une lettre est ajoutée après avoir été reconnue de manière stable pendant environ une seconde.
- **Correction** : suppression du dernier caractère, ajout manuel d’un espace ou effacement complet.
- **Espace automatique** : insertion d’un espace après une durée réglable sans main visible.
- **Synthèse vocale** : lecture en français ou en anglais, avec la voix choisie, via Edge TTS.

## Architecture

```text
main.py
├── views/                 Pages Streamlit
│   ├── login.py           Inscription et connexion
│   ├── accueil.py         Accueil
│   ├── voix.py            Préférence vocale
│   └── camera.py          Webcam, texte et lecture audio
└── core/                  Logique applicative
    ├── auth.py            Validation et authentification bcrypt
    ├── database.py        Accès à SQLite
    ├── video.py           Traitement du flux et composition du texte
    ├── recognition.py     Détection MediaPipe et prédiction
    ├── voices.py          Langues et voix disponibles
    └── tts.py             Synthèse vocale Edge TTS

model/assets/model.p       Modèle ASL préentraîné
scripts/                   Outils de capture et vérification
docs/                      Architecture, journaux et rapport du projet
```

`main.py` configure l’application et la navigation. La page Caméra reçoit le flux via `streamlit-webrtc`. `core/video.py` transmet les images à `core/recognition.py`, qui extrait les repères de la main avec MediaPipe et les soumet au modèle scikit-learn. Les comptes et préférences sont enregistrés dans SQLite (`data/hearme.db`). Pour la lecture, `core/tts.py` demande un MP3 au service Edge TTS.

## Technologies

| Technologie | Utilisation |
|---|---|
| Python 3.11 | Environnement Python retenu dans les journaux du projet. |
| Streamlit | Interface web et navigation. |
| streamlit-webrtc et aiortc | Transmission du flux caméra au processeur Python. |
| OpenCV | Manipulation des images et affichage des repères. |
| MediaPipe | Détection des repères de la main. |
| scikit-learn | Prédiction des lettres avec le modèle préentraîné. |
| NumPy | Préparation des coordonnées utilisées par le modèle. |
| SQLite | Stockage local des comptes et préférences. |
| bcrypt | Hachage des mots de passe. |
| edge-tts | Génération de la lecture audio en français ou en anglais. |

Les versions exactes des bibliothèques Python sont fixées dans [`requirements.txt`](requirements.txt), notamment pour maintenir la compatibilité de MediaPipe avec NumPy et protobuf.

## Installation

### Prérequis

- Python **3.11** recommandé ; les versions des dépendances sont fixées dans `requirements.txt`.
- Git, si vous clonez le dépôt.
- Une webcam et un navigateur autorisant l’accès à la caméra.
- Une connexion Internet pour générer la synthèse vocale avec Edge TTS.

### macOS ou Linux

Depuis la racine du dépôt :

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### Windows (PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Exécution

Activez l’environnement virtuel, puis lancez l’application à la racine du dépôt :

```bash
streamlit run main.py
```

Streamlit affiche une adresse locale dans le terminal et ouvre normalement l’application dans le navigateur. Créez un compte ou connectez-vous, ouvrez **Caméra**, autorisez l’accès à la webcam, puis signez les lettres. Utilisez les contrôles d’édition et sélectionnez la langue avant de cliquer sur **Confirmer et écouter**.

La base SQLite est créée automatiquement dans `data/hearme.db` au premier lancement. Si le navigateur ou le système bloque la caméra, autorisez son accès dans les paramètres du navigateur et rechargez la page. La synthèse vocale nécessite une connexion Internet ; la reconnaissance par modèle s’effectue localement dans l’application après installation des dépendances.

## Limites connues

- Le modèle couvre les lettres statiques de l’alphabet ASL ; les signes dynamiques comme J et Z sont moins bien pris en charge.
- Une seule main est attendue pour produire une prédiction.
- La qualité de reconnaissance dépend du cadrage, de l’éclairage et de la pose.
- La lecture audio dépend de la disponibilité d’Edge TTS et d’une connexion réseau.

Pour plus de détails sur les décisions, les essais consignés et les perspectives, consultez [`docs/rapport-projet.md`](docs/rapport-projet.md) et les journaux dans [`docs/journal/`](docs/journal/).
