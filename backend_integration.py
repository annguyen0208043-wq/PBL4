"""
Module để gửi kết quả nhận diện tiền về Backend API
"""
import requests
from typing import Dict, Optional
import json


class BackendIntegration:
    """Class xử lý tích hợp với Backend API"""
    
    def __init__(self, backend_url: str, api_key: Optional[str] = None):
        """
        Args:
            backend_url: URL của Backend API (VD: http://api.example.com)
            api_key: API key để xác thực (nếu có)
        """
        self.backend_url = backend_url.rstrip('/')
        self.api_key = api_key
        
    def send_detection_result(self, result: Dict) -> bool:
        """
        Gửi kết quả nhận diện về Backend
        
        Args:
            result: Dict chứa thông tin nhận diện từ YOLO
                {
                    "denomination": "50000",
                    "confidence": 0.95,
                    "bbox": {...},
                    "timestamp": "2025-10-20 14:30:22",
                    "image_path": "captures/50000_20251020_143022.jpg"
                }
        
        Returns:
            bool: True nếu gửi thành công, False nếu thất bại
        """
        endpoint = f"{self.backend_url}/api/currency/detection"
        
        headers = {
            'Content-Type': 'application/json',
        }
        
        # Thêm API key vào header nếu có
        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'
        
        try:
            response = requests.post(
                endpoint,
                json=result,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 200:
                print(f"✅ Đã gửi kết quả về Backend: {result.get('denomination')} VND")
                return True
            else:
                print(f"❌ Backend trả về lỗi {response.status_code}: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Lỗi khi gửi về Backend: {e}")
            return False
    
    def send_transaction(self, 
                        denomination: str, 
                        quantity: int = 1,
                        device_id: str = "ESP32-CAM-001") -> Optional[Dict]:
        """
        Gửi thông tin giao dịch về Backend
        
        Args:
            denomination: Mệnh giá tiền (VD: "50000")
            quantity: Số lượng tờ
            device_id: ID của thiết bị ESP32-CAM
        
        Returns:
            Dict response từ backend hoặc None nếu thất bại
        """
        endpoint = f"{self.backend_url}/api/transaction/create"
        
        data = {
            "denomination": denomination,
            "quantity": quantity,
            "amount": int(denomination) * quantity,
            "device_id": device_id,
            "currency": "VND"
        }
        
        headers = {'Content-Type': 'application/json'}
        if self.api_key:
            headers['Authorization'] = f'Bearer {self.api_key}'
        
        try:
            response = requests.post(endpoint, json=data, headers=headers, timeout=10)
            
            if response.status_code in [200, 201]:
                result = response.json()
                print(f"✅ Transaction created: {result.get('transaction_id')}")
                return result
            else:
                print(f"❌ Backend error: {response.status_code}")
                return None
                
        except Exception as e:
            print(f"❌ Error: {e}")
            return None
    
    def check_connection(self) -> bool:
        """Kiểm tra kết nối với Backend"""
        try:
            response = requests.get(f"{self.backend_url}/health", timeout=5)
            return response.status_code == 200
        except:
            return False


# =============================================================================
# Example Usage
# =============================================================================

if __name__ == "__main__":
    # Khởi tạo backend integration
    backend = BackendIntegration(
        backend_url="http://localhost:3000",  # Thay URL Backend của bạn
        api_key="your_api_key_here"  # Thay API key nếu có
    )
    
    # Test kết nối
    print("🔌 Kiểm tra kết nối Backend...")
    if backend.check_connection():
        print("✅ Backend đang hoạt động!")
    else:
        print("❌ Không thể kết nối Backend!")
    
    # Test gửi kết quả nhận diện
    print("\n📤 Test gửi kết quả nhận diện...")
    test_result = {
        "denomination": "50000",
        "confidence": 0.95,
        "bbox": {
            "x1": 100,
            "y1": 50,
            "x2": 400,
            "y2": 300
        },
        "timestamp": "2025-10-20 14:30:22",
        "image_path": "captures/50000_20251020_143022.jpg"
    }
    backend.send_detection_result(test_result)
    
    # Test tạo transaction
    print("\n💰 Test tạo transaction...")
    backend.send_transaction(
        denomination="100000",
        quantity=2,
        device_id="ESP32-CAM-001"
    )
