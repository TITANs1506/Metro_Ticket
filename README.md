# 🚇 Hệ thống Vé Metro Cát Linh - Hà Đông (Crypto Lab)

Dự án mô phỏng hệ thống phát hành và kiểm soát vé tàu điện trên nền tảng Web, tập trung vào việc ứng dụng **Mật mã học (Cryptography)** để bảo mật thông tin vé, chống giả mạo và chống sử dụng lại (Double-spending).

## 🌟 Tính năng nổi bật

- **Máy phát vé tự động:** Hỗ trợ sinh vé lượt (1 chiều) và vé ngày (unlimited).
- **Mã hóa đa tầng:** Sử dụng kết hợp **Ed255519** (Chữ ký số) và **AES-GCM** (Mã hóa đối xứng & Xác thực toàn vẹn).
- **Tối ưu hóa mã QR:** Áp dụng kỹ thuật **Binary Packing** (`struct` trong Python) thay vì JSON, giúp nén dữ liệu vé xuống chỉ còn 11 bytes. Mã QR sinh ra ở Version thấp, cực mỏng và quét siêu nhanh như vé thực tế.
- **State Machine nghiêm ngặt (Cổng Vào / Cổng Ra):** Vé lượt bắt buộc tuân thủ quy trình `Phát hành -> Quẹt Cổng Vào -> Quẹt Cổng Ra -> Thu hồi`.
- **Quét vé siêu tốc:** Giao diện hỗ trợ dán (Ctrl+V) ảnh QR trực tiếp để mô phỏng mắt đọc thẻ từ.

## 🛠️ Cài đặt và Khởi chạy

**1. Cài đặt thư viện:**
Yêu cầu Python 3.8+. Mở terminal tại thư mục dự án và chạy lệnh:

```bash
pip install flask cryptography qrcode zxing-cpp Pillow
```
