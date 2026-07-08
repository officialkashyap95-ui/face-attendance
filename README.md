# 🎓 Face Recognition Attendance System

A real-time, AI-powered attendance system using face recognition. Teachers authenticate via face scan, and student attendance is marked automatically using a webcam — with voice feedback and Excel report generation.

---

## 🚀 Features

- 🔐 **Teacher Face Authentication** — Only the registered teacher can start attendance
- 👤 **Student Face Recognition** — Automatically identifies and marks students present
- 📏 **Distance Detection** — Ensures accurate recognition by validating face distance
- 🗣️ **Voice Feedback** — Speaks attendance confirmations using text-to-speech
- 📊 **Excel Report** — Auto-saves attendance as `.xlsx` with date, time & status
- ✍️ **Manual Override** — Allows manual attendance for absent students

---

## 🛠️ Tech Stack

- **Python 3**
- **OpenCV** — Face detection & LBPH face recognition
- **pyttsx3** — Text-to-speech voice feedback
- **pandas + openpyxl** — Excel report generation
- **NumPy**

---

## 📁 Project Structure

```
face-attendance/
│
├── data/
│   ├── teacher/          # Teacher face images + teacher.txt (ID)
│   └── students/         # Student face images (folder: ID_Name)
│
├── model/
│   └── face_model.yml    # Trained LBPH face model
│
├── attendance/           # Auto-generated Excel reports
├── audios/               # Optional audio files
│
├── register_faces.py     # Register teacher/student faces
├── train_model.py        # Train the face recognition model
├── teacher_login.py      # Teacher face authentication
├── student_attendance.py # Mark student attendance
├── voice.py              # Text-to-speech utility
├── main.py               # Entry point
├── README.md
└── requirement.txt 
```

---

## ⚙️ Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/YOUR_USERNAME/face-attendance.git
cd face-attendance
```

### 2. Install dependencies
```bash
pip install opencv-contrib-python pyttsx3 pandas openpyxl numpy
```

### 3. Register faces
```bash
python3 register_faces.py
```
- Enter `register` as choice
- Enter role: `teacher` or `students`
- Enter numeric ID and name
- Press **SPACE** to capture face images, **ESC** when done

### 4. Train the model
```bash
python3 train_model.py
```

### 5. Run the system
```bash
python3 main.py
```

---

## 🔄 How It Works

1. Teacher stands in front of the webcam for face authentication
2. Once authenticated, the system switches to student attendance mode
3. Each student stands in front of the camera — recognized students are marked **Present**
4. Absent students can be manually marked via terminal input
5. Attendance is saved as an Excel file in the `attendance/` folder

---

## 📸 Distance Requirements

| Mode               | Required Distance |
|--------------------|-------------------|
| Teacher Login      | ~10 cm            |
| Student Attendance | 30 cm – 70 cm     |

---

## 📝 Notes

- The `data/` and `model/` folders are excluded from the repo via `.gitignore` (contains personal face data)
- Attendance reports are saved as `attendance_YYYY-MM-DD_HH-MM-SS.xlsx`

---

## 👤 Author

**Piyush Kashyap**  
[LinkedIn](https://www.linkedin.com/in/piyush-kashyap17) • [GitHub](https://github.com/officialkashyap95-ui)
