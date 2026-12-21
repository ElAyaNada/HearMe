"""Construit data/landmarks.csv à partir du dossier d'images ASL Alphabet.

Usage : python scripts/build_landmarks_csv.py DOSSIER_IMAGES
"""

import csv
import string
import sys
from pathlib import Path

import cv2
import mediapipe as mp

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.features import normalize  # noqa: E402

PER_CLASS = 150
OUT = ROOT / "data" / "landmarks.csv"

images_root = Path(sys.argv[1])
hands = mp.solutions.hands.Hands(static_image_mode=True, min_detection_confidence=0.3)

OUT.parent.mkdir(exist_ok=True)
with open(OUT, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["label"] + [f"f{i}" for i in range(42)])
    for letter in string.ascii_uppercase:
        files = sorted((images_root / letter).glob("*.jpg"))
        step = max(len(files) // PER_CLASS, 1)  # images espacées dans la vidéo
        kept = 0
        for path in files[::step]:
            image = cv2.imread(str(path))
            if image is None:
                continue
            result = hands.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            found = result.multi_hand_landmarks
            if not found or len(found) != 1:
                continue
            coords = []
            for lm in found[0].landmark:
                coords.extend([lm.x, lm.y])
            writer.writerow([letter] + [round(v, 6) for v in normalize(coords)])
            kept += 1
        print(letter, kept, "échantillons")
