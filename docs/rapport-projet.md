# Rapport détaillé du projet HearMe

## 1. Présentation et objectif

HearMe est une application web qui transforme des lettres signées devant une caméra en texte, puis peut lire ce texte à voix haute. L’application combine une interface Streamlit, une reconnaissance visuelle de l’alphabet manuel ASL, une base de données locale pour les comptes et préférences, et un service de synthèse vocale.

Le flux d’utilisation prévu est le suivant :

1. L’utilisateur crée un compte ou se connecte.
2. Il choisit une voix féminine ou masculine.
3. Il ouvre la page Caméra, autorise l’accès à sa caméra et signe les lettres une par une.
4. Il corrige le texte si nécessaire, notamment en supprimant des caractères ou en ajoutant des espaces.
5. Il choisit la langue de lecture, puis confirme pour générer et écouter l’audio.

La reconnaissance est limitée à l’alphabet manuel ASL fourni avec le modèle. Elle ne traduit pas une langue des signes complète et ne reconnaît pas le marocain ni les langues des signes francophones.

## 2. Architecture globale

Le point d’entrée est `main.py`. Au démarrage, il configure la page Streamlit, initialise la base de données et prépare la session utilisateur. Selon l’état de connexion, il affiche soit la page d’authentification, soit les pages de l’application.

```text
Navigateur
   │
   ├── Streamlit : main.py et pages de views/
   │      ├── login.py ── auth.py ── database.py ── SQLite
   │      ├── voix.py ────────────────────────────┘ préférence
   │      └── camera.py
   │             ├── streamlit-webrtc ── vidéo de la caméra
   │             ├── video.py ── recognition.py ── MediaPipe
   │             │                              └── model.p (scikit-learn)
   │             └── tts.py ── Edge TTS ── audio MP3
   └── scripts/ : capture et vérifications locales
```

### Composants principaux

- **Interface et navigation (`main.py`, `views/`)** : les pages sont séparées par fonction. `st.navigation` définit les pages accessibles après connexion. Avant connexion, seule la page de connexion/inscription est proposée.
- **Authentification (`core/auth.py`)** : normalise l’adresse e-mail, vérifie son format, impose une longueur minimale au mot de passe, limite sa taille aux 72 octets acceptés par bcrypt et effectue l’inscription ou la vérification des identifiants.
- **Persistance (`core/database.py`)** : utilise SQLite, crée la table `users` au démarrage et enregistre l’adresse e-mail, le hash du mot de passe, la préférence de voix et la date de création. Le fichier de base est placé dans `data/hearme.db`.
- **Reconnaissance (`core/recognition.py`)** : charge le classifieur sérialisé, exécute MediaPipe sur chaque image et prépare les coordonnées de la main pour la prédiction. Il renvoie la lettre, le cadre et les repères à dessiner.
- **Traitement vidéo et texte (`core/video.py`)** : le processeur WebRTC reçoit les images, demande une prédiction, valide une lettre après environ une seconde de stabilité et accumule le texte. Un verrou protège l’état partagé entre le thread vidéo et l’interface Streamlit.
- **Voix (`core/voices.py`, `core/tts.py`)** : centralise les langues et les voix Edge TTS, puis produit les octets audio MP3 à partir du texte confirmé.
- **Modèle et outillage (`model/`, `scripts/`)** : le dossier `model/` conserve le modèle et le code de démonstration/entraînement d’origine. Les scripts facilitent la capture d’image et la vérification de prédictions sans passer par l’interface web.

## 3. Structure du dépôt

| Chemin | Contenu et responsabilité |
|---|---|
| `main.py` | Initialisation Streamlit, base et navigation selon la session. |
| `views/login.py` | Formulaires d’inscription et de connexion. |
| `views/accueil.py` | Page d’accueil personnalisée. |
| `views/voix.py` | Choix et enregistrement de la préférence vocale. |
| `views/camera.py` | Caméra WebRTC, réglages, affichage et correction du texte, confirmation et lecture audio. |
| `core/auth.py` | Validation des entrées et authentification bcrypt. |
| `core/database.py` | Accès SQLite et opérations sur les comptes. |
| `core/recognition.py` | Prétraitement MediaPipe, prédiction et dessin des repères. |
| `core/video.py` | Cycle de traitement vidéo, stabilisation des lettres, texte et espaces. |
| `core/voices.py` | Correspondance langue/genre/libellé et voix Edge TTS. |
| `core/tts.py` | Synthèse audio MP3. |
| `model/assets/model.p` | Classifieur sérialisé employé par l’application. |
| `model/app.py` | Démonstration locale OpenCV indépendante de Streamlit. |
| `model/getModel.py` | Chaîne de collecte d’exemples et d’entraînement d’un Random Forest. |
| `scripts/snapshot.py` | Capture d’une image de la caméra. |
| `scripts/test_recognition.py` | Prédiction sur une image passée en argument. |
| `scripts/quick_test.py` | Vérification interactive de prédictions via webcam. |
| `docs/journal/` | Notes de développement datées, problèmes, décisions et tests consignés. |
| `docs/architecture.md` | Description d’architecture déjà présente dans le dépôt. |
| `requirements.txt` | Versions figées des dépendances Python. |

## 4. Choix techniques et alternatives écartées

| Choix retenu | Motif observé dans le projet | Alternative écartée ou reportée |
|---|---|---|
| **Streamlit** pour l’interface | Permet de construire rapidement une interface Python avec formulaires, navigation et contrôles interactifs. | Une interface web séparée (par exemple frontend JavaScript et API backend) aurait demandé davantage de composants et d’intégration pour le périmètre du prototype. Cette alternative n’est pas documentée comme ayant été testée. |
| **`streamlit-webrtc`** pour la caméra intégrée | Fournit les images vidéo au processeur Python depuis la page web. | `model/app.py` utilise OpenCV dans une fenêtre de bureau et une boucle de caméra autonome. Cette approche a été conservée comme démo, mais n’a pas été reprise dans l’interface Streamlit. |
| **Réutilisation du modèle ASL préentraîné** | Le modèle existant avait été lancé et sa reconnaissance webcam était jugée fonctionnelle dans le journal du 24 novembre. Cela évitait de devoir collecter un nouveau jeu d’images. | Réentraîner un modèle sur mesure a été écarté pour le parcours principal. `model/getModel.py` reste disponible à titre d’outil, avec des besoins en données et matériel de capture. |
| **SQLite** pour les comptes | Stockage local simple, sans service de base de données à déployer pour le prototype. | Une base serveur (par exemple PostgreSQL) apporterait une meilleure capacité de déploiement multiutilisateur, mais n’était pas nécessaire au contexte local décrit. |
| **bcrypt** pour les mots de passe | Les mots de passe ne sont pas enregistrés en clair ; le hash est vérifié à la connexion. | Stockage du mot de passe brut écarté. Aucun fournisseur d’identité externe n’a été intégré. |
| **Boutons d’interface pour les corrections** | Les commandes de suppression et d’effacement sont accessibles directement dans Streamlit pendant le flux vidéo. | Les touches clavier (Backspace, `c`, `q`) restent dans la démo OpenCV, mais le journal indique que le clavier ne convenait pas à la page Streamlit avec flux vidéo. |
| **Espacement manuel ou automatique** | Le modèle reconnaît des lettres ; le bouton et l’absence prolongée de main permettent d’insérer un espace sans classe de geste dédiée. | Un geste d’espace a été écarté, car le jeu de classes du modèle ne semblait pas en contenir un. |
| **Versions de dépendances épinglées** | Les journaux consignent des incompatibilités entre MediaPipe, NumPy, protobuf, PyArrow et Streamlit. | La migration vers la nouvelle API MediaPipe a été reportée, car elle aurait demandé de revalider le prétraitement et le modèle. |
| **Session Streamlit sans cookie persistant** | Le journal indique que la persistance après rechargement a été volontairement évitée pour garder un mécanisme de session simple. | La connexion persistante a été reportée ; l’utilisateur peut devoir se reconnecter après un rechargement selon le comportement de session. |

## 5. Problèmes rencontrés et solutions consignées

| Problème | Solution rapportée dans les journaux |
|---|---|
| La caméra ne renvoyait pas d’image ou renvoyait `None`. | Vérification de l’accès caméra, de l’indice du périphérique (notamment la caméra de continuité sur Mac) et contrôle de la lecture avant d’utiliser l’image. |
| `mp.solutions` n’était pas disponible avec l’environnement Python/MediaPipe essayé. | Recréation de l’environnement avec Python 3.11 et conservation de MediaPipe 0.10.14. |
| Conflits de versions et erreurs liées à protobuf, NumPy et scikit-learn après installation/mise à jour des dépendances. | Versions rendues explicites dans `requirements.txt`, notamment NumPy 1.26.4, protobuf 4.25.9, MediaPipe 0.10.14 et scikit-learn 1.4.1.post1. |
| Streamlit récent demandait une version protobuf incompatible avec celle attendue par MediaPipe retenu. | Le projet a fixé Streamlit à 1.44.1 et protobuf à 4.25.9 dans le fichier actuel de dépendances. |
| PyArrow récent impliquait une pile NumPy incompatible avec MediaPipe. | PyArrow 17.0.0 a été retenu, comme consigné dans le journal et dans `requirements.txt`. |
| Une page de voix était introuvable et la barre latérale s’affichait avant la connexion. | Passage à `st.navigation` et définition de la liste de pages selon l’état de session ; masquage de la barre latérale avant connexion. |
| `core/video.py` comportait des fragments de versions différentes, dont une erreur de syntaxe et une méthode manquante. | Le journal indique que le fichier a été remplacé en entier pour retrouver une version cohérente comprenant la gestion des espaces. |
| Une lettre supprimée pouvait réapparaître immédiatement, ou l’espace automatique pouvait revenir trop vite. | Réinitialisation du chronomètre de validation après suppression et remise à zéro du délai d’absence de main. |
| La démo OpenCV pouvait utiliser une prédiction non initialisée et le texte disparaissait avec la main. | Initialisation explicite de la prédiction, vérification de lecture de la caméra et affichage du texte accumulé indépendamment de la présence de la main. |

## 6. Tests et résultats consignés

Les résultats ci-dessous sont repris des journaux de développement. Ils ne constituent pas une nouvelle exécution lors de la rédaction de ce rapport.

| Domaine | Résultat rapporté | Réserve |
|---|---|---|
| Modèle et caméra | Le journal du 24 novembre indique que le modèle ASL a été lancé localement et que les lettres fonctionnaient via webcam. | Le test `quick_test.py` devait être relancé après les corrections de versions ; le journal du 25 novembre le marque ensuite comme validé, mais la valeur est notée `[X/Y]` sans nombre exploitable. |
| Authentification | Six tests sont indiqués comme réussis le 25 novembre. | Les cas détaillés et le rapport de test ne figurent pas dans les fichiers examinés. |
| Navigation et choix de voix enregistré | Le journal indique que les tests du jour 4 ont réussi. | Pas de sortie automatisée ou de rapport de test conservé dans le dépôt consulté. |
| Caméra, stabilisation et édition du texte | Les jours 5 et 6 sont marqués terminés avec des tests réussis ; l’ajout d’espace manuel et automatique est noté comme validé. | Les métriques de précision, latence et conditions de test ne sont pas consignées. |
| Synthèse vocale | Le code couvre français/anglais et deux voix sélectionnables. | Le journal marque encore les tests de voix comme à valider : voix femme/homme, deux langues et fonctionnement hors connexion. La synthèse dépend du réseau. |
| Robustesse de bout en bout | Des travaux étaient prévus concernant refus caméra, absence de main, erreurs et sessions, ainsi que des essais avec d’autres personnes. | Aucun résultat final correspondant n’est consigné dans les documents examinés. |

### Outils de vérification disponibles

- `scripts/quick_test.py` permet de saisir la lettre attendue, de capturer une image après un court délai et de comparer la prédiction.
- `scripts/test_recognition.py <image>` affiche le nombre de mains, la lettre prédite et le cadre sur une image.
- `scripts/snapshot.py [nom_fichier]` capture une image pour alimenter une vérification hors interface.
- Le script `model/getModel.py` calcule une précision sur une partition de validation lorsque le jeu de données est disponible ; aucun score reproductible du modèle actuel n’est fourni dans les journaux consultés.

## 7. Limites actuelles

### Reconnaissance

- Le modèle vise l’alphabet ASL et non la langue des signes marocaine, française ou une traduction de phrases signées.
- Le traitement actuel ne prédit que si une seule main est détectée : l’entrée doit contenir exactement 42 coordonnées.
- Les lettres qui dépendent du mouvement, notamment J et Z, sont signalées comme difficiles. Le système traite surtout une pose à partir d’une image et ne modélise pas explicitement une séquence temporelle de geste.
- La lettre est répétée dans le texte si elle reste prédite stable ; l’utilisateur doit donc gérer le rythme des signes et corriger le texte si une répétition indésirable survient.
- La qualité de détection peut dépendre de l’éclairage, du cadrage, de la caméra et de la variété des exemples d’entraînement. Aucun benchmark représentatif n’est fourni.

### Application et exploitation

- La base SQLite est locale au projet, ce qui convient à une démonstration mais ne définit pas une stratégie de déploiement multiutilisateur ou de sauvegarde.
- La session n’est pas conçue pour rester connectée après un rechargement complet.
- Edge TTS nécessite Internet ; en cas d’indisponibilité, l’interface affiche une erreur générale et aucune génération n’est possible.
- Le code d’entraînement dépend d’un jeu d’images local et sa structure de chemins doit être vérifiée avant une nouvelle exécution.
- Le README racine est vide, et la page d’accueil contient encore la mention « Caméra (bientôt disponible) » malgré la présence de la page caméra.
- Les journaux ont des éléments à compléter (`[X/Y]`, tests vocaux à valider) ; les résultats doivent être confirmés avant d’être présentés comme des mesures définitives.

## 8. Perspectives d’amélioration

### Priorité proche : fiabiliser et documenter

1. Exécuter et consigner les tests de bout en bout sur une installation propre : création de compte, connexion, caméra, édition du texte et lecture audio.
2. Compléter les essais Edge TTS pour les quatre combinaisons voix/langue, puis vérifier et documenter le comportement hors connexion.
3. Tester explicitement le refus caméra, l’absence de main, la déconnexion, les erreurs de réseau et les cas de plusieurs mains.
4. Compléter le README racine avec l’installation, le lancement (`streamlit run main.py`), les prérequis caméra, les limites ASL et les crédits/licences du modèle.
5. Corriger le message d’accueil pour qu’il corresponde à l’état actuel de la page Caméra.

### Améliorer la reconnaissance

1. Constituer un jeu de test reproductible avec plusieurs personnes, conditions d’éclairage, distances et orientations ; rapporter précision par lettre et matrice de confusion.
2. Étudier un modèle temporel pour les signes dynamiques comme J et Z, au lieu de prédire chaque image indépendamment.
3. Évaluer les besoins avant d’ajouter la prise en charge de plusieurs mains ou d’une autre langue des signes ; cela exige des données et un modèle adaptés, pas seulement un changement d’interface.
4. Comparer l’inférence actuelle et la nouvelle API MediaPipe dans une branche de travail, en gardant les mêmes images de test afin de contrôler les régressions.

### Préparer un déploiement plus large

- Séparer la configuration (chemins, service audio, paramètres WebRTC) du code et documenter les exigences réseau/caméra.
- Si l’application devient multiutilisateur, envisager une base serveur et une gestion de session plus robuste que le stockage SQLite local et la session temporaire.
- Ajouter une gestion d’erreurs plus précise pour distinguer l’absence de réseau, une erreur du service TTS et une absence de texte.
- Définir une politique de conservation et de protection des données avant tout déploiement public ; le prototype ne stocke pas de vidéo dans le flux décrit, mais conserve les comptes localement.

## 9. Conclusion

Le dépôt contient un prototype fonctionnel structuré autour d’un parcours complet : authentification, préférence vocale, reconnaissance de lettres ASL depuis une caméra, édition du texte et synthèse vocale. Les journaux rapportent des validations pour plusieurs étapes, ainsi que des corrections de compatibilité et de gestion du texte. Les résultats détaillés de reconnaissance et la validation finale de la synthèse vocale restent à documenter. La prochaine étape utile est donc de compléter les essais de bout en bout, de rendre les instructions d’installation reproductibles et de préciser les performances et limites du modèle.
