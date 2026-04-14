import cv2
from utils.drowsiness import is_sleepy
from utils.yolo_detector import detect_objects

# CHANGE IMAGE HERE
img = cv2.imread("test_images/mobile.jpg")

if img is None:
    print("Error: Could not read image 'test_images/mobile.jpg'")
else:
    detected = detect_objects(img)

    if is_sleepy(img):
        result = "Sleeping 😴"
    elif any(x in detected for x in ["bottle", "cup", "glass", "wine glass", "bowl"]):
        result = "Drinking 🍺"
    elif "cell phone" in detected:
        result = "Mobile 📱"
    else:
        result = "Safe ✅"

    print("Result:", result)

    cv2.imshow("Test Image", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()
