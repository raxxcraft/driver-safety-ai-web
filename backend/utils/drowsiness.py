import cv2
import numpy as np

# MediaPipe might fail on Python 3.13
try:
    import mediapipe as mp
    # Check if tasks API is available since solutions is missing
    if hasattr(mp, 'tasks'):
        HAS_MEDIAPIPE = False # We'll stick to fallback for now as tasks needs .task files
    else:
        from mediapipe.python.solutions import face_mesh as mp_face
        face_mesh = mp_face.FaceMesh(max_num_faces=1, refine_landmarks=True)
        HAS_MEDIAPIPE = True
except Exception:
    HAS_MEDIAPIPE = False

# Fallback Detectors
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')

from scipy.spatial import distance

LEFT_EYE = [33, 160, 158, 133, 153, 144]
RIGHT_EYE = [362, 385, 387, 263, 373, 380]

def eye_aspect_ratio(landmarks, eye):
    A = distance.euclidean(landmarks[eye[1]], landmarks[eye[5]])
    B = distance.euclidean(landmarks[eye[2]], landmarks[eye[4]])
    C = distance.euclidean(landmarks[eye[0]], landmarks[eye[3]])
    return (A + B) / (2.0 * C)

def lip_distance(landmarks):
    return distance.euclidean(landmarks[13], landmarks[14])

import time

_sleep_start_time = None
ALERT_SECONDS = 5.0

def is_sleepy(frame, manual=False):
    global _sleep_start_time
    annotated_frame = frame.copy()
    eyes_closed_now = False

    if HAS_MEDIAPIPE:
        try:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = face_mesh.process(rgb)
            if result.multi_face_landmarks:
                for face in result.multi_face_landmarks:
                    h, w, _ = frame.shape
                    landmarks = [(int(p.x*w), int(p.y*h)) for p in face.landmark]
                    
                    # Highlight eyes for context
                    for pt in LEFT_EYE + RIGHT_EYE:
                        cv2.circle(annotated_frame, landmarks[pt], 2, (0, 255, 0), -1)

                    ear = (eye_aspect_ratio(landmarks, LEFT_EYE) +
                           eye_aspect_ratio(landmarks, RIGHT_EYE)) / 2.0
                    mouth_opening = lip_distance(landmarks)
                    eye_dist = distance.euclidean(landmarks[LEFT_EYE[0]], landmarks[RIGHT_EYE[3]])
                    
                    # Drowsiness condition
                    if ear < 0.18 or (mouth_opening / eye_dist) > 0.7:
                        # Draw red circles on sleepy eyes to indicate closure
                        for pt in LEFT_EYE + RIGHT_EYE:
                            cv2.circle(annotated_frame, landmarks[pt], 4, (0, 0, 255), -1)
                        eyes_closed_now = True
        except:
            pass
    
    # Fallback Logic (OpenCV Haar Cascades)
    if not eyes_closed_now:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.2, 5)
        for (x, y, w, h) in faces:
            roi_gray = gray[y:y+h, x:x+w]
            cv2.rectangle(annotated_frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            eyes = eye_cascade.detectMultiScale(roi_gray, 1.1, 10) 
            for (ex, ey, ew, eh) in eyes:
                cv2.rectangle(annotated_frame, (x+ex, y+ey), (x+ex+ew, y+ey+eh), (0, 255, 0), 2)
                
            if len(eyes) == 0:
                cv2.rectangle(annotated_frame, (x, y), (x+w, y+h), (0, 0, 255), 3)
                cv2.putText(annotated_frame, "EYES CLOSED", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                eyes_closed_now = True
                break
            
    # Timer Logic bypassing for manual upload
    if eyes_closed_now:
        if manual:
            return True, annotated_frame
            
        if _sleep_start_time is None:
            _sleep_start_time = time.time()
            
        elapsed = time.time() - _sleep_start_time
        if elapsed >= ALERT_SECONDS:
            return True, annotated_frame
        else:
            # Draw visual countdown so user sees it tracking
            cv2.putText(annotated_frame, f"CLOSING: {elapsed:.1f}s / {ALERT_SECONDS}s", (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 165, 255), 3)
            return False, annotated_frame
    else:
        _sleep_start_time = None
        return False, annotated_frame

