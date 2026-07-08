from teacher_login import teacher_login
from student_attendance import mark_attendance

def main():
    print("🔐 Starting Face Recognition Attendance System")

    authenticated = teacher_login()

    if authenticated:
        print("📋 Starting student attendance...")
        mark_attendance()
        print("✅ Attendance process completed")
    else:
        print("❌ Access denied. Teacher authentication failed.")

if __name__ == "__main__":
    main()
