from flask import Flask, request, jsonify, render_template, Response
from flask_cors import CORS
from ultralytics import YOLO
import cv2
import numpy as np
import os
from datetime import datetime
from backend_integration import BackendIntegration

app = Flask(__name__)
CORS(app)  # Enable CORS for web interface

# Get absolute path to model
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "runs/detect/train4/weights/best.pt")

# Load model YOLO đã train
model = YOLO(MODEL_PATH)

# Tạo folder lưu ảnh nếu chưa có
CAPTURES_DIR = os.path.join(BASE_DIR, "captures")
os.makedirs(CAPTURES_DIR, exist_ok=True)

# Cấu hình Backend (Thay đổi URL và API key của bạn)
# BACKEND_URL = "http://localhost:3000" 
BACKEND_URL = None # URL Backend API
BACKEND_API_KEY = None  # API key nếu có, để None nếu không cần

# Khởi tạo Backend Integration
backend = None
if BACKEND_URL:
    backend = BackendIntegration(BACKEND_URL, BACKEND_API_KEY)
    print(f"🔗 Backend Integration: {BACKEND_URL}")

@app.route("/detect", methods=["POST"])
def detect_money():
    try:
        # Nhận dữ liệu ảnh từ ESP32-CAM
        file_bytes = np.frombuffer(request.data, np.uint8)
        img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

        if img is None:
            return jsonify({"status": "ERROR", "error": "Cannot decode image"}), 400

        # Kiểm tra xem có yêu cầu lưu ảnh không
        save_image = request.headers.get('X-Save-Image', 'false').lower() == 'true'

        # Chạy nhận dạng
        results = model(img)
        names = model.names

        if len(results[0].boxes) == 0:
            if not save_image:  # Chỉ in log nếu không phải real-time stream
                print("❌ Không phát hiện tiền.")
            return jsonify({"status": "NO_DETECTION", "message": "Không phát hiện tiền"})

        # Lấy đối tượng có độ tin cậy cao nhất
        best_box = results[0].boxes[0]
        cls_id = int(best_box.cls[0])
        conf = float(best_box.conf[0])
        label = names[cls_id]
        
        # Lấy tọa độ bounding box (x1, y1, x2, y2)
        x1, y1, x2, y2 = best_box.xyxy[0].cpu().numpy()
        bbox = {
            "x1": int(x1),
            "y1": int(y1),
            "x2": int(x2),
            "y2": int(y2)
        }

        # Ngưỡng độ tin cậy
        CONFIDENCE_THRESHOLD = 0.6
        
        if conf > CONFIDENCE_THRESHOLD:
            print(f"✅ OK - Detected: {label} VND - Confidence: {conf:.2%}")
            
            # Vẽ bounding box lên ảnh
            img_with_box = img.copy()
            cv2.rectangle(img_with_box, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
            
            # Vẽ label
            text = f"{label} VND ({conf:.2%})"
            cv2.putText(img_with_box, text, (int(x1), int(y1)-10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            
            # Lưu ảnh đã nhận diện
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(CAPTURES_DIR, f"{label}_{timestamp}.jpg")
            cv2.imwrite(filename, img_with_box)
            
            print(f"✅ Nhận diện thành công! Đã lưu: {filename}")
            
            # Chuẩn bị response
            response_data = {
                "status": "SUCCESS",
                "denomination": label,  # Mệnh giá tiền (10000, 20000, 50000...)
                "confidence": round(conf, 4),
                "bbox": bbox,
                "saved_image": filename,
                "message": f"Nhận diện {label} VND",
                "timestamp": timestamp
            }
            
            # Gửi kết quả về Backend nếu có
            if backend:
                backend_data = {
                    "denomination": label,
                    "confidence": round(conf, 4),
                    "bbox": bbox,
                    "timestamp": datetime.now().isoformat(),
                    "image_path": filename
                }
                backend.send_detection_result(backend_data)
            
            return jsonify(response_data)
        else:
            print(f"⚠️ Độ tin cậy thấp: {conf:.2%}")
            return jsonify({
                "status": "LOW_CONFIDENCE",
                "denomination": label,
                "confidence": round(conf, 4),
                "bbox": bbox,
                "message": f"Độ tin cậy thấp ({conf:.2%})"
            })

    except Exception as e:
        print(f"❌ Error: {e}")
        return jsonify({"status": "ERROR", "error": str(e)}), 500


@app.route("/health", methods=["GET"])
def health_check():
    """Endpoint kiểm tra server có hoạt động không"""
    return jsonify({"status": "OK", "message": "Server đang hoạt động"}), 200


@app.route("/", methods=["GET"])
def index():
    """Trang web interface"""
    return render_template("index.html")


@app.route("/esp32_test", methods=["GET"])
def esp32_test():
    """Trang test ESP32-CAM với capture_upload endpoint"""
    return render_template("esp32_test.html")


if __name__ == "__main__":
    print("🚀 Server nhận diện tiền đang khởi động...")
    print(f"📦 Model: {MODEL_PATH}")
    print(f"📁 Ảnh sẽ được lưu tại: {CAPTURES_DIR}")
    print(f"🌐 Server: http://0.0.0.0:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
