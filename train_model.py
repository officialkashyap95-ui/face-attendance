import cv2
import numpy as np
import os

# ==============================
# PATHS
# ==============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
MODEL_DIR = os.path.join(BASE_DIR, "model")

os.makedirs(MODEL_DIR, exist_ok=True)

# ==============================
# FACE MODELS
# ==============================
recognizer = cv2.face.LBPHFaceRecognizer_create()
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

faces = []
ids = []

# ==============================
# TRAIN FUNCTION
# ==============================
def train_folder(role):
    role_dir = os.path.join(DATA_DIR, role)

    if not os.path.exists(role_dir):
        print(f"⚠️ Folder not found: {role_dir}")
        return

    for person in os.listdir(role_dir):
        if "_" not in person:
            print(f"Skipping invalid folder: {person}")
            continue

        id_str, name = person.split("_", 1)

        if not id_str.isdigit():
            print(f"Invalid ID folder: {person}")
            continue

        person_id = int(id_str)
        person_path = os.path.join(role_dir, person)

        for img_name in os.listdir(person_path):
            img_path = os.path.join(person_path, img_name)

            if not img_name.lower().endswith((".jpg", ".png", ".jpeg")):
                continue

            img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                continue

            faces.append(img)
            ids.append(person_id)

        print(f"✅ Loaded {role}: {name} (ID {person_id})")


# ==============================
# TRAIN TEACHER & STUDENTS
# ==============================
train_folder("teacher")
train_folder("students")

# ==============================
# TRAIN & SAVE MODEL
# ==============================
recognizer.train(faces, np.array(ids))
recognizer.save(os.path.join(MODEL_DIR, "face_model.yml"))

print("🎉 Model trained successfully")
print("Total faces:", len(faces))
print("Unique IDs:", set(ids))
