import cv2
import time
import os
import requests
from flask import Flask, Response
from flask_cors import CORS
from ultralytics import YOLO
from deepface import DeepFace

app = Flask(__name__)
CORS(app)

# Backend API Endpoint (Node.js runs on port 5000)
BACKEND_URL = "http://localhost:5000/api/v1/threats"

# Load YOLOv8 model
model = YOLO('yolov8n.pt')

# Path to authorized reference image
AUTHORIZED_IMAGE_PATH = "authorized_face/passport_size_pic.jpeg"

# Initialize Webcam
cap = cv2.VideoCapture(0)

# Cooldown Tracking to prevent request spam
last_alert_time = 0
COOLDOWN_SECONDS = 4  

def verify_face(cropped_face_img):
    """Compares the detected face with the authorized reference image using DeepFace"""
    if not os.path.exists(AUTHORIZED_IMAGE_PATH):
        print("⚠️ Warning: Authorized reference image not found at", AUTHORIZED_IMAGE_PATH)
        return False 
    
    try:
        temp_path = "temp_detected.jpg"
        cv2.imwrite(temp_path, cropped_face_img)
        
        # Verify against authorized face using VGG-Face
        result = DeepFace.verify(
            img1_path=temp_path, 
            img2_path=AUTHORIZED_IMAGE_PATH, 
            enforce_detection=False,
            model_name="VGG-Face"
        )
        
        if os.path.exists(temp_path):
            os.remove(temp_path)
            
        return result['verified']
    except Exception as e:
        print("Face verification error:", e)
        return False

def generate_frames(camera_id=1):
    global last_alert_time
    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        # Run YOLOv8 inference
        results = model(frame)
        annotated_frame = results[0].plot()

        for r in results:
            for box in r.boxes:
                cls_id = int(box.cls[0])
                label = model.names[cls_id]
                confidence = float(box.conf[0])

                # Trigger verification strictly on person class with >80% confidence
                if confidence > 0.80 and label == 'person':
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    h, w, _ = frame.shape
                    x1, y1 = max(0, x1), max(0, y1)
                    x2, y2 = min(w, x2), min(h, y2)
                    
                    person_crop = frame[y1:y2, x1:x2]

                    threat_type = "AUTHORIZED_PERSON"
                    if person_crop.shape[0] > 30 and person_crop.shape[1] > 30:
                        is_authorized = verify_face(person_crop)
                        if not is_authorized:
                            threat_type = "UNAUTHORIZED_PERSON"
                    else:
                        threat_type = "UNAUTHORIZED_PERSON"

                    current_time = time.time()
                    if current_time - last_alert_time > COOLDOWN_SECONDS:
                        payload = {
                            "camera_id": camera_id,
                            "threat_type": threat_type,
                            "confidence": confidence
                        }
                        try:
                            response = requests.post(BACKEND_URL, json=payload, timeout=2)
                            print(f"📡 Logged Event -> Type: {threat_type} | Confidence: {confidence:.2f} | Status: {response.status_code}")
                        except Exception as e:
                            print("❌ Error communicating with backend:", e)
                            
                        last_alert_time = current_time

        # Encode frame as JPEG for browser streaming
        ret, buffer = cv2.imencode('.jpg', annotated_frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

@app.route('/video_feed')
@app.route('/video_feed/<int:camera_id>')
def video_feed(camera_id=1):
    return Response(generate_frames(camera_id), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    print("🚀 Starting Flask Video Stream Server on http://localhost:5001...")
    app.run(host='0.0.0.0', port=5001, debug=False, threaded=True)