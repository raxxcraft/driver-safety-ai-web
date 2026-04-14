from ultralytics import YOLO

import cv2

model = YOLO("yolov8s.pt")  # Higher accuracy Small model

# Target classes we care about displaying
TARGET_CLASSES = {"cell phone", "remote", "calculator", "bottle", "cup", "glass", "wine glass", "bowl"}

def detect_objects(frame):
    results = model(frame, conf=0.18, imgsz=640, verbose=False)

    detected = []
    annotated_frame = frame.copy()
    
    for r in results:
        for box in r.boxes:
            cls = int(box.cls[0])
            name = model.names[cls]
            detected.append(name)
            
            # Draw bounding box if it's a target object (mobile or drinking)
            if name in TARGET_CLASSES:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                conf = float(box.conf[0])
                
                color = (0, 165, 255) if name in {"cell phone", "remote", "calculator"} else (255, 0, 255)
                
                cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 3)
                label = f"{name} {conf:.2f}"
                cv2.putText(annotated_frame, label, (x1, max(10, y1 - 10)), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)

    return detected, annotated_frame
