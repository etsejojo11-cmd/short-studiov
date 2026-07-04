# ShortsStudio 🎬

Un logiciel de montage vidéo avec interface graphique, capable de :
- **Télécharger** des vidéos depuis un lien YouTube, TikTok ou Instagram
- **Générer automatiquement des shorts viraux** en détectant les passages les plus
  intenses (analyse du volume audio) et en les recadrant en format vertical 9:16
- Faire du **montage manuel** : découper un passage précis, recadrer, incruster
  du texte, ajouter une musique de fond

---

## ⚠️ Important — droits d'auteur

Télécharge et republie uniquement du contenu dont tu as le droit (tes propres
vidéos, contenu libre de droits, ou autorisation explicite). Republier du
contenu d'autrui sans droit peut violer les conditions d'utilisation des
plateformes et la loi sur le droit d'auteur.

---

## 1. Installer Python (si ce n'est pas déjà fait)

1. Va sur **https://www.python.org/downloads/**
2. Télécharge la dernière version (3.10, 3.11 ou 3.12 recommandé)
3. **Important sur Windows** : coche bien la case *"Add python.exe to PATH"*
   avant de cliquer sur "Install Now"
4. Sur Mac, l'installeur officiel suffit. Sur Linux, Python est généralement
   déjà installé (sinon : `sudo apt install python3 python3-tk python3-pip`)

Pour vérifier que ça a fonctionné, ouvre un terminal (invite de commande sur
Windows, Terminal sur Mac/Linux) et tape :
```
python --version
```
(ou `python3 --version` sur Mac/Linux)

---

## 2. Installer les dépendances du logiciel

Ouvre un terminal **dans le dossier `ShortsStudio`** (astuce : sur Windows,
ouvre le dossier dans l'explorateur, tape `cmd` dans la barre d'adresse et
appuie sur Entrée), puis tape :

```
pip install -r requirements.txt
```
(ou `pip3 install -r requirements.txt` sur Mac/Linux)

Cela installe automatiquement :
- `yt-dlp` (téléchargement vidéo)
- `moviepy` (montage vidéo)
- `imageio-ffmpeg` (moteur vidéo, inclus automatiquement, pas besoin d'installer ffmpeg séparément)
- `Pillow` et `numpy` (traitement d'image et de données)

Cette étape peut prendre 1 à 2 minutes.

**Sur Linux uniquement**, si l'interface graphique ne se lance pas, installe
aussi Tkinter :
```
sudo apt install python3-tk
```

---

## 3. Lancer le logiciel

Toujours dans le dossier `ShortsStudio`, tape :
```
python main.py
```
(ou `python3 main.py` sur Mac/Linux)

Une fenêtre s'ouvre avec 3 onglets.

---

## 4. Utilisation

### Onglet 1 — Télécharger
Colle un lien YouTube / TikTok / Instagram, clique sur "Télécharger". La
vidéo est enregistrée dans le dossier `downloads/`.

### Onglet 2 — Shorts Auto
Choisis une vidéo téléchargée, indique combien de shorts tu veux et leur
durée, puis clique sur "Analyser et générer les shorts". Le logiciel repère
automatiquement les passages où le son est le plus intense (souvent les
moments les plus marquants), les découpe et les recadre en vertical. Les
résultats sont dans le dossier `outputs/`.

### Onglet 3 — Montage manuel
Choisis une vidéo, indique précisément le début et la fin du passage à
garder (en secondes), le format d'export, un texte à incruster si tu veux,
et éventuellement une musique de fond. Clique sur "Exporter le short".

---

## Dépannage

- **"pip n'est pas reconnu"** → Réinstalle Python en cochant bien "Add to PATH".
- **Le téléchargement échoue** → Les plateformes changent parfois leurs
  protections ; mets à jour yt-dlp avec `pip install -U yt-dlp`.
- **L'export est lent** → C'est normal, le montage vidéo demande de la
  puissance de calcul ; la durée dépend de la longueur du clip et de la
  puissance de ton ordinateur.
- **Erreur liée à tkinter (Linux)** → `sudo apt install python3-tk`

---

## Structure du projet

```
ShortsStudio/
├── main.py                 # Interface graphique (à lancer)
├── downloader.py            # Téléchargement des vidéos (yt-dlp)
├── highlight_detector.py    # Détection automatique des meilleurs passages
├── editor.py                 # Montage : recadrage, texte, musique, export
├── requirements.txt
├── downloads/                # Vidéos téléchargées (créé automatiquement)
└── outputs/                  # Shorts générés (créé automatiquement)
```
