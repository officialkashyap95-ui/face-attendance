import cv2
import os
import shutil

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

# ==============================
# DISTANCE SETTINGS
# ==============================
REAL_FACE_WIDTH = 0.14    # meters
FOCAL_LENGTH = 257        # calibrated
MIN_DISTANCE = 0.095
MAX_DISTANCE = 0.105

def calculate_distance(face_width_pixels):
    return (REAL_FACE_WIDTH * FOCAL_LENGTH) / face_width_pixels

# ==============================
# REGISTER FACE
# ==============================
def register(name, role, id_):
    folder = os.path.join(DATA_DIR, role, f"{id_}_{name}")
    os.makedirs(folder, exist_ok=True)

    # Save teacher ID to teacher.txt
    if role.lower() == "teacher":
        teacher_file = os.path.join(DATA_DIR, "teacher", "teacher.txt")
        with open(teacher_file, "w") as f:
            f.write(str(id_))
        print(f"✅ Teacher ID saved to {teacher_file}")

    cam = cv2.VideoCapture(0)
    count = 0
    print("Press SPACE to capture | ESC to exit")

    while True:
        ret, frame = cam.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        for (x, y, w, h) in faces:
            distance = calculate_distance(w)
            box_color = (0, 255, 0) if MIN_DISTANCE <= distance <= MAX_DISTANCE else (0, 0, 255)
            status = "Distance OK" if MIN_DISTANCE <= distance <= MAX_DISTANCE else "Adjust Distance"
            cv2.rectangle(frame, (x, y), (x+w, y+h), box_color, 2)
            cv2.putText(frame, f"{distance:.2f} m", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, box_color, 2)
            cv2.putText(frame, status, (x, y+h+20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, box_color, 2)

        cv2.imshow("Register Face", frame)
        key = cv2.waitKey(1)

        if key == 27:  # ESC
            break
        elif key == 32 and len(faces) == 1 and MIN_DISTANCE <= distance <= MAX_DISTANCE:
            face = gray[y:y+h, x:x+w]
            cv2.imwrite(f"{folder}/{count}.jpg", face)
            print(f"Image saved ({count})")
            count += 1
        elif key == 32:
            print("❌ Face not in correct distance. Adjust first.")

    cam.release()
    cv2.destroyAllWindows()
    print("✅ Registration complete.")

# ==============================
# DELETE FACE
# ==============================
def delete_face(role, id_, name):
    folder = os.path.join(DATA_DIR, role, f"{id_}_{name}")
    if os.path.exists(folder):
        shutil.rmtree(folder)  # delete folder and all images
        print(f"🗑️ Deleted {folder} successfully.")

    # If teacher, remove teacher.txt
    if role.lower() == "teacher":
        teacher_file = os.path.join(DATA_DIR, "teacher", "teacher.txt")
        if os.path.exists(teacher_file):
            os.remove(teacher_file)
            print(f"🗑️ Removed teacher ID file: {teacher_file}")

if __name__ == "__main__":
    choice = input("Enter choice (register/delete): ").lower()
    role = input("Enter role (teacher/students): ").lower()
    id_ = input("Enter numeric ID: ")
    name = input("Enter name: ")

    if choice == "register":
        register(name, role, id_)
    elif choice == "delete":
        delete_face(role, id_, name)
    else:
        print("❌ Invalid choice")
