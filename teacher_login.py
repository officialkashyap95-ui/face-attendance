import cv2
import os
from voice import speak_async   # non-blocking voice

# ==============================
# DISTANCE SETTINGS
# ==============================
REAL_FACE_WIDTH = 0.14   # meters
FOCAL_LENGTH = 257
MIN_DISTANCE = 0.095
MAX_DISTANCE = 0.105

# ==============================
# LBPH SETTINGS
# ==============================
CONF_THRESHOLD = 40          # ✅ relaxed & realistic
FACE_SIZE = (200, 200)      # ✅ fixed face size

# ==============================
# BASE DIR
# ==============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))    # It tell the full path of file
TEACHER_FILE = os.path.join(BASE_DIR, "data", "teacher", "teacher.txt")
MODEL_PATH = os.path.join(BASE_DIR, "model", "face_model.yml")

# ==============================
# LOAD TEACHER ID
# ==============================
if not os.path.exists(TEACHER_FILE):
    raise FileNotFoundError("❌ Teacher not registered.")

with open(TEACHER_FILE, "r") as f:
    TEACHER_ID = int(f.read().strip())

# ==============================
# LOAD FACE MODEL
# ==============================
if not os.path.exists(MODEL_PATH):
    raise FileNotFoundError("❌ Face model not trained.")

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(MODEL_PATH)

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# ==============================
# DISTANCE CALCULATION
# ==============================
def calculate_distance(face_width_pixels):
    return (REAL_FACE_WIDTH * FOCAL_LENGTH) / face_width_pixels

# ==============================
# TEACHER LOGIN
# ==============================
def teacher_login():
    cam = cv2.VideoCapture(0)
    print("🔍 Scanning teacher face...")
    speak_async("Scanning teacher face")

    authenticated = False

    while True:
        ret, frame = cam.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        # ❌ Allow only one face
        if len(faces) != 1:
            cv2.imshow("Teacher Login", frame)
            if cv2.waitKey(1) == 27:
                break
            continue

        for (x, y, w, h) in faces:          # X - axis , y - axis , width , height
            distance = calculate_distance(w)

            # Distance validation
            distance_ok = MIN_DISTANCE <= distance <= MAX_DISTANCE
            box_color = (0, 255, 0) if distance_ok else (0, 0, 255)
            status = "Distance OK" if distance_ok else "Adjust Distance"

            # ==============================
            # FACE PREPROCESSING (CRITICAL)
            # ==============================
            face_roi = gray[y:y+h, x:x+w]
            face_roi = cv2.resize(face_roi, FACE_SIZE)
            face_roi = cv2.equalizeHist(face_roi)

            predicted_id, conf = recognizer.predict(face_roi)

            print(f"ID:{predicted_id}  CONF:{conf:.2f}  DIST:{distance:.2f}m")

            # Draw UI
            cv2.rectangle(frame, (x, y), (x+w, y+h), box_color, 2)
            cv2.putText(frame, f"{distance:.2f} m", (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, box_color, 2)
            cv2.putText(frame, status, (x, y+h+22),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)
            cv2.putText(frame, f"Conf: {conf:.1f}", (x, y+h+45),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

            # ==============================
            # STRICT AUTHENTICATION
            # ==============================
            if (
                predicted_id == TEACHER_ID and
                conf < CONF_THRESHOLD and
                distance_ok
            ):
                authenticated = True
                break

        cv2.imshow("Teacher Login", frame)

        if authenticated:
            cam.release()
            cv2.destroyAllWindows()
            print("✅ Teacher authenticated. Class started.")
            speak_async("Teacher authenticated. Class has started.")
            return True

        if cv2.waitKey(1) == 27:
            break

    cam.release()
    cv2.destroyAllWindows()
    print("❌ Teacher authentication failed.")
    speak_async("Teacher authentication failed.")
    return False

# ==============================
# RUN DIRECTLY
# ==============================
if __name__ == "__main__":
    teacher_login()
