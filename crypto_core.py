import os
import struct
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import ed25519

# 1. Khởi tạo khóa ngẫu nhiên khi server chạy (Trong thực tế lưu ở HSM)
AES_KEY = AESGCM.generate_key(bit_length=128) # 128-bit AES là đủ mạnh và nhẹ
PRIVATE_KEY = ed25519.Ed25519PrivateKey.generate()
PUBLIC_KEY = PRIVATE_KEY.public_key()

def pack_and_secure_ticket(t_id, t_type, frm_idx, to_idx, exp_time):
    """
    Quy trình 4 bước tối ưu (Tuyệt vời để thuyết trình):
    """
    # BƯỚC 1: TỐI ƯU HÓA DỮ LIỆU (Binary Packing)
    # Thay vì dùng JSON tốn ~100 bytes, ta nén thành cấu trúc nhị phân:
    # >I (4 bytes), B (1 byte), B (1 byte), B (1 byte), I (4 bytes) -> Tổng cộng đúng 11 bytes!
    payload_bytes = struct.pack(">IBBBI", t_id, t_type, frm_idx, to_idx, exp_time)
    
    # BƯỚC 2: KÝ XÁC THỰC (Ed255519)
    # Ký lên 11 bytes dữ liệu -> Sinh ra chữ ký cố định dài 64 bytes.
    signature = PRIVATE_KEY.sign(payload_bytes)
    
    # BƯỚC 3: GHÉP CHUỖI
    # Dữ liệu cần mã hóa = Chữ ký (64b) + Payload (11b) = 75 bytes
    data_to_encrypt = signature + payload_bytes
    
    # BƯỚC 4: MÃ HÓA (AES-GCM)
    # Ẩn đi chữ ký và hành trình của khách hàng.
    aesgcm = AESGCM(AES_KEY)
    nonce = os.urandom(12) # Sinh Nonce 12 bytes
    
    # Hàm encrypt sẽ tự động nối thêm 16 bytes Auth Tag vào cuối Ciphertext
    ciphertext = aesgcm.encrypt(nonce, data_to_encrypt, None)
    
    # Đóng gói Token: Nonce (12) + Ciphertext_and_Tag (75 + 16 = 91) = 103 bytes.
    # Base64 của 103 bytes sẽ cho ra chuỗi text cực ngắn, làm QR code rất "thưa" và dễ quét.
    return base64.urlsafe_b64encode(nonce + ciphertext).decode('utf-8')

def unpack_and_verify_ticket(token):
    try:
        # 1. Decode Token
        raw_data = base64.urlsafe_b64decode(token)
        nonce, ciphertext = raw_data[:12], raw_data[12:]
        
        # 2. GIẢI MÃ (AES-GCM)
        aesgcm = AESGCM(AES_KEY)
        decrypted = aesgcm.decrypt(nonce, ciphertext, None) # Sai khóa hoặc bị sửa Tag sẽ văng lỗi ngay
        
        # 3. TÁCH DỮ LIỆU
        # 64 bytes đầu luôn là chữ ký, còn lại là Payload (11 bytes)
        signature, payload_bytes = decrypted[:64], decrypted[64:]
        
        # 4. XÁC MINH CHỮ KÝ (Ed255519)
        # Chống trường hợp kẻ gian biết key AES tự tạo payload giả
        PUBLIC_KEY.verify(signature, payload_bytes)
        
        # 5. GIẢI NÉN DỮ LIỆU NHỊ PHÂN
        t_id, t_type, frm_idx, to_idx, exp_time = struct.unpack(">IBBBI", payload_bytes)
        
        ticket_data = {
            "id": t_id,
            "type": "single" if t_type == 0 else "day",
            "frm_idx": frm_idx,
            "to_idx": to_idx,
            "exp": exp_time
        }
        return ticket_data, True, "Hợp lệ"
        
    except Exception as e:
        return None, False, "Vé không hợp lệ, giả mạo hoặc sai mã hóa!"