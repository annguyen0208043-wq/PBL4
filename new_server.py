from flask import Flask, request, jsonify
from flask_cors import CORS
from ultralytics import YOLO
import cv2
import numpy as np
import os
from datetime import datetime

# ====== CẤU HÌNH SERVER ======
app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "runs/detect/train4/weights/best.pt")
CAPTURES_DIR = os.path.join(BASE_DIR, "captures")
os.makedirs(CAPTURES_DIR, exist_ok=True)

print("🚀 Khởi động server nhận diện tiền...")
print(f"📦 Model: {MODEL_PATH}")
print(f"📁 Lưu ảnh tại: {CAPTURES_DIR}")

# ====== LOAD MODEL ======
model = YOLO(MODEL_PATH)

# ====== NHẬN ẢNH TỪ ESP32-CAM ======
@app.route("/detect", methods=["POST"])
def detect_money():
    try:
        # Nhận dữ liệu ảnh từ ESP32-CAM
        file_bytes = np.frombuffer(request.data, np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        if img is None:
            print("❌ Không đọc được ảnh từ ESP32-CAM.")
            return jsonify({"status": "ERROR", "error": "Cannot decode image"}), 400

        # Chạy mô hình YOLOv8
        results = model(img)
        names = model.names

        # Kiểm tra có phát hiện không
        if len(results[0].boxes) == 0:
            print("❌ Không phát hiện tiền.")
            return jsonify({"status": "NO_DETECTION", "message": "Không phát hiện tiền"})

        # Lấy box có độ tin cậy cao nhất
        best_box = results[0].boxes[0]
        cls_id = int(best_box.cls[0])
        conf = float(best_box.conf[0])
        label = names[cls_id]

        # Lấy tọa độ box
        x1, y1, x2, y2 = best_box.xyxy[0].cpu().numpy()
        bbox = {"x1": int(x1), "y1": int(y1), "x2": int(x2), "y2": int(y2)}

        CONFIDENCE_THRESHOLD = 0.6

        # Vẽ box & lưu ảnh
        img_box = img.copy()
        cv2.rectangle(img_box, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
        text = f"{label} ({conf:.2%})"
        cv2.putText(img_box, text, (int(x1), int(y1)-10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(CAPTURES_DIR, f"{label}_{timestamp}.jpg")
        cv2.imwrite(filename, img_box)

        print(f"✅ Nhận diện: {label} - {conf:.2%} - Lưu tại {filename}")

        response_data = {
            "status": "SUCCESS" if conf > CONFIDENCE_THRESHOLD else "LOW_CONFIDENCE",
            "label": label,
            "confidence": round(conf, 4),
            "bbox": bbox,
            "saved_image": filename,
            "timestamp": timestamp
        }

        return jsonify(response_data)

    except Exception as e:
        print(f"❌ Lỗi xử lý: {e}")
        return jsonify({"status": "ERROR", "error": str(e)}), 500


# ====== KIỂM TRA SERVER ======
@app.route("/health", methods=["GET"])
def health_check():
    return jsonify({"status": "OK", "message": "Server hoạt động"}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
