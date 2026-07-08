import cv2
import os
import pandas as pd
from datetime import datetime
from voice import speak

# ==============================
# BASE DIRECTORY
# ==============================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==============================
# LOAD TEACHER ID
# ==============================
TEACHER_FILE = os.path.join(BASE_DIR, "data", "teacher", "teacher.txt")

def load_teacher_id():
    if not os.path.exists(TEACHER_FILE):
        raise FileNotFoundError("❌ teacher.txt not found")
    with open(TEACHER_FILE, "r") as f:
        return int(f.read().strip())

TEACHER_ID = load_teacher_id()

# ==============================
# CONSTANTS (UNCHANGED)
# ==============================
CONF_THRESHOLD = 40
REAL_FACE_WIDTH = 0.14
FOCAL_LENGTH = 780.0
MIN_DISTANCE = 0.30
MAX_DISTANCE = 0.70
FACE_SIZE = (200, 200)

# ==============================
# LOAD STUDENTS
# ==============================
STUDENTS_DIR = os.path.join(BASE_DIR, "data", "students")

def load_students(folder):
    students = {}
    for dirname in os.listdir(folder):
        if "_" not in dirname:
            continue
        id_str, name = dirname.split("_", 1)
        if id_str.isdigit():
            students[int(id_str)] = name
    print("Loaded students:", students)
    return students

STUDENTS = load_students(STUDENTS_DIR)

# ==============================
# FACE RECOGNIZER
# ==============================
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(os.path.join(BASE_DIR, "model", "face_model.yml"))

face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# ==============================
# DISTANCE CALCULATION
# ==============================
def calculate_distance(w):
    if w <= 0:
        return None
    return (REAL_FACE_WIDTH * FOCAL_LENGTH) / w

# ==============================
# MARK ATTENDANCE
# ==============================
def mark_attendance():
    cam = cv2.VideoCapture(0)

    present_ids = set()
    spoken_ids = set()

    print("📋 Student attendance started.")
    speak("Student attendance has started.")

    while True:
        ret, frame = cam.read()
        if not ret:
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        # ✅ SAME AS TEACHER: ALLOW ONLY ONE FACE
        if len(faces) != 1:
            cv2.imshow("Student Attendance", frame)
            if cv2.waitKey(1) == 27:
                break
            continue

        for (x, y, w, h) in faces:   # X - axis , y - axis , width , height
            distance = calculate_distance(w)

            # ==============================
            # FACE PREPROCESSING (SAME AS TEACHER)
            # ==============================
            face_roi = gray[y:y+h, x:x+w]
            face_roi = cv2.resize(face_roi, FACE_SIZE)
            face_roi = cv2.equalizeHist(face_roi)

            id_, conf = recognizer.predict(face_roi)

            print(f"ID:{id_}  CONF:{conf:.2f}  DIST:{distance:.2f}")

            # 🚫 Ignore teacher
            if id_ == TEACHER_ID:
                cv2.rectangle(frame,(x,y),(x+w,y+h),(0,165,255),2)
                cv2.putText(frame,"Teacher",(x,y-10),
                            cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,165,255),2)
                continue

            # 🚫 Distance check
            if distance is None or not (MIN_DISTANCE <= distance <= MAX_DISTANCE):
                cv2.rectangle(frame,(x,y),(x+w,y+h),(0,0,255),2)
                cv2.putText(frame,"Out of Range",(x,y-10),
                            cv2.FONT_HERSHEY_SIMPLEX,0.7,(0,0,255),2)
                continue

            # ✅ Valid student
            if id_ in STUDENTS and conf < CONF_THRESHOLD:
                present_ids.add(id_)
                name = STUDENTS[id_]

                if id_ not in spoken_ids:
                    speak(f"Attendance marked for {name}")
                    spoken_ids.add(id_)

                color = (0,255,0)
                label = name
            else:
                color = (0,0,255)
                label = "Unknown"

            cv2.rectangle(frame,(x,y),(x+w,y+h),color,2)
            cv2.putText(frame,label,(x,y-10),
                        cv2.FONT_HERSHEY_SIMPLEX,0.8,color,2)
            cv2.putText(frame,f"{distance:.2f} m",
                        (x,y+h+22),
                        cv2.FONT_HERSHEY_SIMPLEX,0.6,color,2)
            cv2.putText(frame,f"Conf: {conf:.1f}",
                        (x,y+h+45),
                        cv2.FONT_HERSHEY_SIMPLEX,0.6,color,2)

        cv2.imshow("Student Attendance", frame)

        if cv2.waitKey(1) == 27:
            break

    cam.release()
    cv2.destroyAllWindows()

    # ==============================
    # MANUAL ATTENDANCE (UNCHANGED)
    # ==============================
    absent_ids = [sid for sid in STUDENTS if sid not in present_ids]

    if absent_ids:
        print("\n❌ Absent students:")
        for sid in absent_ids:
            print(f"ID: {sid} | Name: {STUDENTS[sid]}")

        speak("Please enter student ID for manual attendance.")

        while True:
            manual_id = input("Enter ID to mark present (ENTER to finish): ").strip()

            if manual_id == "":
                break

            if not manual_id.isdigit():
                print("❌ Invalid ID")
                continue

            manual_id = int(manual_id)

            if manual_id in absent_ids:
                present_ids.add(manual_id)
                absent_ids.remove(manual_id)
                print(f"✅ Manually marked present: {STUDENTS[manual_id]}")
                speak(f"Attendance marked for {STUDENTS[manual_id]}")
            else:
                print("❌ ID not in absent list")

    save_excel(present_ids)

# ==============================
# SAVE EXCEL
# ==============================
def save_excel(present_ids):
    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")
    time_file = now.strftime("%H-%M-%S")

    attendance_dir = os.path.join(BASE_DIR, "attendance")
    os.makedirs(attendance_dir, exist_ok=True)

    file_path = os.path.join(
        attendance_dir,
        f"attendance_{date}_{time_file}.xlsx"
    )

    df = pd.DataFrame(columns=["ID", "Name", "Date", "Time", "Status"])

    for sid, name in STUDENTS.items():
        status = "Present" if sid in present_ids else "Absent"
        df.loc[len(df)] = [sid, name, date, time, status]

    df.to_excel(file_path, index=False, engine="openpyxl")

    print("✅ Attendance saved:", file_path)
    speak("Attendance has been saved successfully.")

# ==============================
# RUN
# ==============================
if __name__ == "__main__":
    mark_attendance()
