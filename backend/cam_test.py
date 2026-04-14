import cv2
print("Opening camera...")
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Could not open camera 0")
    cap = cv2.VideoCapture(1)
    if not cap.isOpened():
        print("Could not open camera 1 either")
    else:
        print("Opened camera 1")
else:
    print("Opened camera 0")
ret, frame = cap.read()
if ret:
    print(f"Captured frame of shape {frame.shape}")
else:
    print("Failed to capture frame")
cap.release()
