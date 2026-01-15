🎯 Face Recognition Attendance System (AI + Flask + MySQL)

An advanced AI-powered Face Recognition Attendance System that automatically marks attendance using real-time face recognition, stores records in MySQL, and provides a Flask-based web dashboard with date-wise filtering and Excel export.

This project demonstrates an end-to-end AIML system combining Computer Vision, Deep Learning, Database, and Web Development.

🚀 Features

📸 Real-time face recognition using webcam

🧠 CNN-based face embeddings (DeepFace – VGG-Face)

📊 Confidence score (%) for each recognition

🗄️ Attendance stored in MySQL database

🌐 Flask web dashboard

📅 Date-wise attendance filter

📥 Export attendance to Excel (.xlsx)

🚫 Duplicate attendance prevention (per day)

🧠 Technology Stack
AI / ML

Python

OpenCV

DeepFace (VGG-Face)

NumPy

Backend & Database

Flask

MySQL

mysql-connector-python

Frontend

HTML

CSS

Tools

VS Code

GitHub

Virtual Environment (venv)

🏗️ Project Architecture
FaceRecognitionAttendance/
│
├── dataset/                # Registered face images
├── encodings/              # Face embeddings (.pkl)
├── templates/
│   └── index.html          # Flask dashboard UI
│
├── face_registration.py   # Face registration via webcam
├── encode_faces.py         # Face embedding generation
├── recognize_faces.py      # Real-time face recognition
├── app.py                  # Flask web application
├── db.py                   # MySQL connection
├── README.md
└── requirements.txt

⚙️ How the System Works

Face Registration

Capture multiple face images per person

Store images in dataset folder

Face Encoding

CNN extracts facial features

Converts faces into numerical embeddings

Face Recognition

Live webcam feed

Face embeddings compared using cosine similarity

Confidence score calculated

Attendance Marking

Attendance stored in MySQL

Duplicate entries avoided per day

Web Dashboard

View attendance in browser

Filter by date

Export to Excel

🛠️ Installation & Setup
1️⃣ Clone the Repository
git clone https://github.com/Itsabhinav1907/Face-Recognition-Attendance-System
cd FaceRecognitionAttendance

2️⃣ Create Virtual Environment
python -m venv venv
venv\Scripts\activate

3️⃣ Install Dependencies
pip install -r requirements.txt

4️⃣ Create MySQL Database
CREATE DATABASE face_attendance;
USE face_attendance;

CREATE TABLE attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50),
    date DATE,
    time TIME,
    confidence FLOAT
);

5️⃣ Configure Database

Update db.py:

password="YOUR_MYSQL_PASSWORD"

▶️ How to Run
Step 1: Register Faces
python face_registration.py

Step 2: Generate Face Encodings
python encode_faces.py

Step 3: Run Face Recognition
python recognize_faces.py

Step 4: Run Flask Dashboard
python app.py


Open browser:

http://127.0.0.1:5000

📊 Output

Live face recognition with confidence %

Attendance stored in MySQL

Web dashboard with date filter

Excel export with proper date & time formatting

🎓 Use Cases

College / school attendance

Office attendance system

AI-based identity verification (academic)

🚧 Limitations

Requires camera access

Best performance with frontal faces

Not optimized for very large crowds

🔮 Future Enhancements

Admin login system

Role-based access

Cloud deployment

Mobile-friendly UI

Masked face recognition

👨‍🎓 Author

Abhinav Singh
BTech CSE (AI & ML)
Christ University

🔗 GitHub: https://github.com/Itsabhinav1907

⭐ Support

If you like this project, give it a ⭐ on GitHub.
Feel free to fork, improve, or use it for academic purposes.
