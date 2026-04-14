from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import cv2

from utils.drowsiness import is_sleepy, HAS_MEDIAPIPE
from utils.yolo_detector import detect_objects
from utils.config import ALERTS
import os
import numpy as np

# Optional Custom Model Integration
CUSTOM_MODEL = None
try:
    if os.path.exists("models/custom_model.h5"):
        import tensorflow as tf
        CUSTOM_MODEL = tf.keras.models.load_model("models/custom_model.h5")
        CLASSES = ["drinking", "mobile", "safe", "sleepy"]
        print("Loaded custom model for verification.")
except Exception as e:
    print(f"Custom model load error: {e}")

print("-" * 30)
print(f"AI SYSTEM STATUS:")
print(f"  MediaPipe: {'ACTIVE' if HAS_MEDIAPIPE else 'INACTIVE (Using Fallback)'}")
print(f"  Custom Model: {'ACTIVE' if CUSTOM_MODEL else 'INACTIVE (Run train_model.py)'}")
print("-" * 30)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_cap = None

def get_camera():
    global _cap
    if _cap is None or not _cap.isOpened():
        _cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        _cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        _cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    return _cap

from collections import Counter

import threading
import time
from fastapi.responses import StreamingResponse
import base64

# State Smoothing
state_history = []
HISTORY_SIZE = 5

_latest_frame = None
_latest_state = "safe"

def ai_processing_loop():
    global _latest_frame, _latest_state, state_history
    print("Starting background AI capture loop...")
    cap = get_camera()
    while True:
        ret, frame = cap.read()
        if not ret:
            time.sleep(0.1)
            continue

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        hsv[:,:,2] = cv2.equalizeHist(hsv[:,:,2])
        enhanced_frame = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

        detected, ann_frame = detect_objects(enhanced_frame)
        is_drowsy, final_frame = is_sleepy(ann_frame)
        
        custom_state = None
        if CUSTOM_MODEL:
            try:
                img = cv2.resize(enhanced_frame, (224, 224))
                img = img / 255.0
                img = np.expand_dims(img, axis=0)
                pred = CUSTOM_MODEL.predict(img, verbose=0)
                idx = np.argmax(pred[0])
                if pred[0][idx] > 0.65:
                    custom_state = ["drinking", "mobile", "safe", "sleepy"][idx]
            except: pass

        raw_state = "safe"
        if is_drowsy or custom_state == "sleepy":
            raw_state = "sleepy"
        elif any(x in detected for x in ["bottle", "cup", "glass", "wine glass", "bowl"]) or custom_state == "drinking":
            raw_state = "drinking"
        elif any(x in detected for x in ["cell phone", "remote", "calculator", "mouse", "book"]) or custom_state == "mobile":
            raw_state = "mobile"

        state_history.append(raw_state)
        if len(state_history) > HISTORY_SIZE:
            state_history.pop(0)
        
        state = Counter(state_history).most_common(1)[0][0]
        _latest_state = state
        
        # Embed state info on the final frame
        color = (0, 255, 0)
        if state != "safe": color = (0, 0, 255)
        cv2.putText(final_frame, f"STATUS: {state.upper()}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)

        ret, buffer = cv2.imencode('.jpg', final_frame)
        if ret:
            _latest_frame = buffer.tobytes()

threading.Thread(target=ai_processing_loop, daemon=True).start()

def frame_generator():
    global _latest_frame
    while True:
        if _latest_frame is not None:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + _latest_frame + b'\r\n')
        time.sleep(0.03)

@app.get("/video_feed")
def video_feed():
    return StreamingResponse(frame_generator(), media_type="multipart/x-mixed-replace; boundary=frame")

@app.get("/status")
def get_status():
    global _latest_state
    voice, text = ALERTS.get(_latest_state, ALERTS["safe"])
    return {"state": _latest_state, "message": text, "voice": voice}

@app.post("/analyze-image")
async def analyze_image(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return {"state": "error", "message": "Invalid Image Format", "voice": "Error processing image"}

        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        hsv[:,:,2] = cv2.equalizeHist(hsv[:,:,2])
        enhanced_frame = cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)

        detected, ann_frame = detect_objects(enhanced_frame)
        is_drowsy, final_frame = is_sleepy(ann_frame, manual=True)
        
        custom_state = None
        if CUSTOM_MODEL:
            try:
                img = cv2.resize(enhanced_frame, (224, 224))
                img = img / 255.0
                img = np.expand_dims(img, axis=0)
                pred = CUSTOM_MODEL.predict(img, verbose=0)
                idx = np.argmax(pred[0])
                if pred[0][idx] > 0.65:
                    custom_state = ["drinking", "mobile", "safe", "sleepy"][idx]
            except: pass

        raw_state = "safe"
        if is_drowsy or custom_state == "sleepy":
            raw_state = "sleepy"
        elif any(x in detected for x in ["bottle", "cup", "glass", "wine glass", "bowl"]) or custom_state == "drinking":
            raw_state = "drinking"
        elif any(x in detected for x in ["cell phone", "remote", "calculator", "mouse", "book"]) or custom_state == "mobile":
            raw_state = "mobile"

        state = raw_state
        print(f"DEBUG Image Upload: YOLO={detected}, State={state}")
        
        # Draw status on image
        color = (0, 255, 0) if state == "safe" else (0, 0, 255)
        cv2.putText(final_frame, f"STATUS: {state.upper()}", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 1, color, 3)

        # Convert to base64 for frontend display
        _, buffer = cv2.imencode('.jpg', final_frame)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        
        voice, text = ALERTS.get(state, ALERTS["safe"])
        return {"state": state, "message": text, "voice": voice, "image_base64": img_base64}
    except Exception as e:
        import traceback
        return {"state": "error", "message": f"Server Error: {str(e)}", "voice": "Critical error"}
