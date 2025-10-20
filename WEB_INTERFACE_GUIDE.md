# 🌐 Hướng dẫn sử dụng Web Interface - Real-time Detection

## 🎯 Tính năng mới:

✅ **Xem camera trực tiếp trên web browser**  
✅ **Nhận diện real-time** khi đưa tiền vào  
✅ **Auto-detect mode** tự động nhận diện liên tục  
✅ **Manual capture** chụp và nhận diện khi cần  
✅ **Statistics** theo dõi số lượng và độ chính xác  

---

## 📋 SETUP - 3 BƯỚC

### Bước 1: Cài thư viện mới

```powershell
cd D:\PBL4\AI
pip install flask-cors
```

### Bước 2: Upload code lên ESP32-CAM

1. Mở `camera/ESP32CAM_Currency_Detection/ESP32CAM_Currency_Detection.ino`
2. Upload lên ESP32-CAM (với Upload Speed 921600)
3. Mở Serial Monitor (115200 baud)
4. **Lưu lại IP address** hiển thị (ví dụ: `192.168.1.105`)

### Bước 3: Chạy Python Server

```powershell
cd D:\PBL4\AI
python server.py
```

---

## 🚀 SỬ DỤNG

### 1. Mở Web Interface

**Trên máy tính:**
```
http://localhost:5000
```

**Hoặc từ điện thoại/máy khác (cùng mạng WiFi):**
```
http://10.138.128.45:5000
```

### 2. Kết nối Camera

1. Trong web, nhập **IP của ESP32-CAM** vào ô input  
   (IP được hiển thị trong Serial Monitor, ví dụ: `192.168.1.105`)

2. Click nút **"🔗 Kết nối Camera"**

3. Camera stream sẽ xuất hiện!

### 3. Nhận diện tiền

**Cách 1: Manual (Khuyến nghị)**
- Đưa tờ tiền vào trước camera
- Click nút **"📸 Chụp & Nhận diện"**
- Xem kết quả hiển thị bên phải

**Cách 2: Auto-detect**
- Click nút **"🔄 Auto-detect: OFF"** để bật
- Hệ thống sẽ tự động nhận diện mỗi 2 giây
- Click lại để tắt

---

## 🖥️ Giao diện

```
┌─────────────────────────────────────────────────────┐
│          💵 Currency Detection System               │
├───────────────────────┬─────────────────────────────┤
│                       │  ⚙️ Camera Settings         │
│   📷 Live Camera      │  [10.138.128.xxx]          │
│      Feed             │  [🔗 Kết nối Camera]       │
│                       │                             │
│   [Camera Stream]     │  ┌─────────────────────┐   │
│                       │  │   50000 VND         │   │
│                       │  │   Độ tin cậy: 92%   │   │
│                       │  └─────────────────────┘   │
│                       │                             │
│                       │  [📸 Chụp & Nhận diện]     │
│                       │  [🔄 Auto-detect: OFF]     │
│                       │                             │
│                       │  📊 Statistics              │
│                       │  Tổng số ảnh: 15           │
│                       │  Thành công: 12            │
│                       │  Confidence TB: 88%        │
└───────────────────────┴─────────────────────────────┘
```

---

## 📱 Truy cập từ điện thoại

1. **Điện thoại phải cùng WiFi** với máy tính

2. **Mở trình duyệt** (Chrome/Safari)

3. **Truy cập:**
   ```
   http://[IP_MÁY_TÍNH]:5000
   ```
   Ví dụ: `http://10.138.128.45:5000`

4. **Nhập IP ESP32-CAM** và kết nối

5. **Sử dụng như trên máy tính!**

---

## 🎮 Controls

| Nút | Chức năng |
|-----|-----------|
| 🔗 Kết nối Camera | Kết nối với ESP32-CAM |
| 📸 Chụp & Nhận diện | Chụp ảnh và gửi đến AI nhận diện |
| 🔄 Auto-detect | Bật/tắt nhận diện tự động |

---

## 🔍 Quy trình hoạt động

```
1. ESP32-CAM stream video qua HTTP
   ↓
2. Web browser hiển thị real-time
   ↓
3. User click "Chụp & Nhận diện" hoặc bật Auto-detect
   ↓
4. Lấy frame hiện tại gửi đến Python Server
   ↓
5. YOLO model nhận diện
   ↓
6. Kết quả hiển thị trên web
```

---

## 📊 Tính năng Statistics

Theo dõi:
- **Tổng số ảnh** đã nhận diện
- **Số lượng thành công** (phát hiện được tiền)
- **Confidence trung bình** (độ chính xác)

---

## ⚙️ Cấu hình

### Tốc độ Auto-detect

Trong file `templates/index.html`, tìm dòng:
```javascript
detectionInterval = setInterval(captureAndDetect, 2000);
```

Thay `2000` (ms) thành:
- `1000` = nhanh hơn (1 giây)
- `3000` = chậm hơn (3 giây)

### Độ phân giải camera

Trong ESP32-CAM code:
```cpp
config.frame_size = FRAMESIZE_VGA;  // 640x480
```

Có thể thay bằng:
- `FRAMESIZE_SVGA` = 800x600 (cao hơn)
- `FRAMESIZE_QVGA` = 320x240 (nhanh hơn)

---

## 🐛 Troubleshooting

### ❌ Không kết nối được camera

**Kiểm tra:**
1. ESP32-CAM đã upload code chưa?
2. Serial Monitor hiển thị IP chưa?
3. IP nhập đúng chưa?
4. Cùng mạng WiFi chưa?

**Test:**
```
Mở trình duyệt, truy cập: http://[IP_ESP32]/
```
Phải thấy trang web của ESP32-CAM.

### ❌ Camera hiển thị nhưng không nhận diện

**Kiểm tra:**
1. Python server đang chạy? (`python server.py`)
2. IP Python server trong web đúng chưa?
3. Firewall có chặn port 5000 không?

**Test:**
```powershell
curl http://localhost:5000/health
```
Phải trả về: `{"status":"OK"}`

### ❌ Nhận diện sai

**Cải thiện:**
1. Đưa tờ tiền gần camera hơn (10-30cm)
2. Ánh sáng tốt
3. Tờ tiền phẳng, không nhăn
4. Không bị che khuất

---

## 💡 Tips

### Tăng tốc độ nhận diện:
1. Giảm độ phân giải camera xuống QVGA
2. Tăng `detectInterval` lên 3-5 giây
3. Không dùng Auto-detect, chỉ chụp khi cần

### Tăng độ chính xác:
1. Dùng SVGA resolution
2. Ánh sáng tốt
3. Khoảng cách 15-20cm
4. Background đơn sắc

### Tiết kiệm CPU:
1. Tắt Auto-detect
2. Chỉ nhận diện khi click button
3. Tăng interval giữa các lần detect

---

## 🌟 Ưu điểm so với phiên bản cũ

| Phiên bản cũ | Phiên bản mới (Web) |
|--------------|---------------------|
| Chụp mỗi 2 giây tự động | Xem live stream, chụp khi cần |
| Chỉ xem log trong Serial | Giao diện web đẹp, dễ dùng |
| Không xem được camera | Xem camera real-time |
| Khó debug | Thấy ngay kết quả trên web |
| Chỉ dùng trên máy có Serial | Dùng từ bất kỳ thiết bị nào |

---

## 📞 Hỗ trợ

Nếu gặp vấn đề:
1. Check Serial Monitor của ESP32-CAM
2. Check terminal của Python server
3. Check Console của trình duyệt (F12)
4. Đảm bảo tất cả đều cùng mạng WiFi

---

**Chúc bạn sử dụng hiệu quả! 🚀💵**
