"""Enregistre des échantillons de landmarks avec la webcam.

Usage : python scripts/collect_landmarks.py [LETTRES]
Exemples : python scripts/collect_landmarks.py        (A à Z)
           python scripts/collect_landmarks.py MNST   (seulement ces lettres)
"""

import csv
import string
import sys
import time
from pathlib import Path

import cv2
import mediapipe as mp

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.features import normalize  # noqa: E402

PER_LETTER = 80
INTERVAL = 0.15  # secondes entre deux échantillons
OUT = ROOT / "data" / "landmarks.csv"

letters = sys.argv[1].upper() if len(sys.argv) > 1 else string.ascii_uppercase
hands = mp.solutions.hands.Hands(static_image_mode=True, min_detection_confidence=0.5)

cap = cv2.VideoCapture(0)
OUT.parent.mkdir(exist_ok=True)
new_file = not OUT.exists()


def show(frame, text):
    cv2.putText(frame, text, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
    cv2.imshow("Collecte", frame)
    return cv2.waitKey(1) & 0xFF


try:
    with open(OUT, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["label"] + [f"f{i}" for i in range(42)])

        for letter in letters:
            # Attente : préparez le signe, puis ESPACE
            while True:
                ok, frame = cap.read()
                if not ok:
                    sys.exit("Impossible de lire la caméra.")
                key = show(
                    frame, f"Lettre {letter} : ESPACE pour demarrer (q = quitter)"
                )
                if key == ord("q"):
                    sys.exit("Arrêt demandé.")
                if key == 32:
                    break

            # Enregistrement : bougez légèrement la main pendant la prise
            count, last = 0, 0.0
            while count < PER_LETTER:
                ok, frame = cap.read()
                if not ok:
                    sys.exit("Impossible de lire la caméra.")
                found = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                found = found.multi_hand_landmarks
                if found and len(found) == 1 and time.time() - last > INTERVAL:
                    coords = []
                    for lm in found[0].landmark:
                        coords.extend([lm.x, lm.y])
                    writer.writerow([letter] + [round(v, 6) for v in normalize(coords)])
                    count += 1
                    last = time.time()
                key = show(frame, f"{letter} : {count}/{PER_LETTER}")
                if key == ord("q"):
                    sys.exit("Arrêt demandé.")
            f.flush()
            print(letter, ":", count, "échantillons enregistrés")
finally:
    cap.release()
    cv2.destroyAllWindows()
