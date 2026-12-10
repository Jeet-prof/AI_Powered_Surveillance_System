# AI-Powered Surveillance System

An intelligent real-time surveillance and monitoring application combining computer vision (YOLOv8 and face recognition) with a Node.js backend, SQLite storage, and a web dashboard.

## Features
- **Real-Time Object & Person Detection:** Uses YOLOv8 (`yolov8n.pt`) in `detector.py` to detect activity from live video feeds.
- **Authorized Face Verification:** Compares detected faces against reference images stored in `authorized_face/` to distinguish known individuals from unauthorized entrants.
- **Alert & Event Logging:** Stores detection events, timestamps, and alert records in a local SQLite database (`surveillance.db`).
- **Full-Stack Web Interface:** Backend API (`surveillance-backend` / `server.js`) and frontend dashboard (`surveillance-frontend`) for viewing live status, logs, and alerts.

## Tech Stack
- **Computer Vision & AI:** Python, OpenCV, Ultralytics YOLOv8
- **Backend:** Node.js, Express
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite

## Project Structure
```text
AI_Powered_Surveillance_System/
├── authorized_face/          # Reference images of authorized personnel
├── surveillance-backend/     # Backend API services and server logic
├── surveillance-frontend/    # Web dashboard UI files
├── detector.py               # YOLOv8 & face-recognition detection script
├── server.js                 # Node.js server entry point
├── yolov8n.pt                # Pre-trained YOLOv8 nano model weights
├── package.json              # Node.js dependencies and scripts
├── requirements.txt          # Python dependencies
├── .gitignore                # Ignored environment, cache, and database files
└── README.md                 # Project documentation
