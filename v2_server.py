from flask import Flask, jsonify
from ultralytics import YOLO
import cv2, numpy as np, requests, os
from datetime import datetime

app = Flask(__name__)
MODEL_PATH = "runs/detect/train4/weights/best.pt"
model = YOLO(MODEL_PATH)

ESP32_CAM_IP = "http://10.163.100.141"
 # ← đổi IP ESP32-CAM ở đây
CAPTURES_DIR = "captures"
os.makedirs(CAPTURES_DIR, exist_ok=True)

@app.route("/detect_from_cam", methods=["GET"])
def detect_from_cam():
    try:
        # 📸 Lấy ảnh trực tiếp từ ESP32-CAM
        resp = requests.get(f"{ESP32_CAM_IP}/capture", timeout=5)
        if resp.status_code != 200:
            return jsonify({"status": "ERROR", "message": "Không lấy được ảnh từ ESP32-CAM"}), 400

        file_bytes = np.frombuffer(resp.content, np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        results = model(img)
        names = model.names
        if len(results[0].boxes) == 0:
            return jsonify({"status": "NO_DETECTION"})

        best_box = results[0].boxes[0]
        cls_id = int(best_box.cls[0])
        conf = float(best_box.conf[0])
        label = names[cls_id]

        x1, y1, x2, y2 = best_box.xyxy[0].cpu().numpy().astype(int)
        cv2.rectangle(img, (x1,y1), (x2,y2), (0,255,0), 2)
        cv2.putText(img, f"{label} ({conf:.2f})", (x1, y1-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)

        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(CAPTURES_DIR, f"{label}_{ts}.jpg")
        cv2.imwrite(filename, img)

        return jsonify({
            "status": "SUCCESS",
            "label": label,
            "confidence": round(conf, 4),
            "saved_image": filename
        })

    except Exception as e:
        return jsonify({"status": "ERROR", "error": str(e)}), 500


@app.route("/health")
def health(): return jsonify({"status": "OK"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
