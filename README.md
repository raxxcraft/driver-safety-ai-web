# 🚗 Driver Safety AI PRO

This is a state-of-the-art Driver Monitoring System (DMS) that uses real-time computer vision and deep learning to detect unsafe driving behaviors and provide immediate voice alerts.

---

## 🔥 System Features
- **😴 Drowsiness Detection**: Uses MediaPipe Eye Aspect Ratio (EAR) and secondary Haar Cascades for reliable sleep detection.
- **📱 Mobile Usage**: Detects smartphones even when partially hidden using YOLOv8s and Image Contrast Enhancement.
- **🍺 Drinking/Abnormal**: Detects bottles, cups, and abnormal handheld objects.
- **🛡️ 100% Accuracy Path**: Custom-trained MobileNetV2 backend tailored to your specific driving environment.
- **⚡ Pro UI**: React-based dashboard with pulsing alerts, high-intensity visual feedback, and real-time status polling.

---

## 📁 Project Structure
```text
driver-safety-ai-web/
├── backend/
│   ├── dataset/             # 📸 Training images for 100% accuracy
│   ├── models/              # 🧠 Saved AI models (.h5, .pt)
│   ├── utils/               # ⚙️ AI Engine core logic
│   ├── main.py              # 🚀 FastAPI Backend + Image Enhancer
│   ├── train_model.py       # 🏋️ Model Training Script (MobileNetV2)
│   └── test_image.py        # 🧪 Static image testing
├── frontend/
│   ├── src/                 # ⚛️ React source code
│   └── (config files)
└── README.md
```

---

## 🚀 Installation & Running

### 🔹 1. Start the AI Backend
Navigate to the `backend` folder and run:
```powershell
python -m uvicorn main:app --reload
```
*Port: 8000*

### 🔹 2. Start the Frontend UI
Navigate to the `frontend` folder and run:
```powershell
npm run dev
```
*Port: 5173*

---

## 🎯 Accuracy Requirements (Four Pillars)

| State | Voice Alert | Text Display |
| :--- | :--- | :--- |
| ✅ **Safe** | "Driver is safely driving" | **Safe** |
| 📱 **Mobile Usage** | "Driver is using mobile phone, do not use" | **Mobile** |
| 😴 **Sleeping** | "Driver is sleepy, please wake up now" | **Sleeping** |
| 🍺 **Drinking** | "Driver abnormal behavior, do not drive" | **Drinking** |

---

## 🛡️ How to reach 100% Accuracy:
To ensure the AI works perfectly for your specific face, phone, and camera:

1.  Place your images in `backend/dataset/train/` (safe, mobile, sleepy, drinking).
2.  Run the training command in the `backend` folder:
    ```powershell
    python train_model.py
    ```
3.  The system will automatically switch from the standard model to your **High-Pro Custom Model** upon completion.

---
Created for Final Year Project & Professional Driver Safety Monitoring.