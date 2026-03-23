import os
import struct
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import ed25519

AES_KEY = AESGCM.generate_key(bit_length=128)
PRIVATE_KEY = ed25519.Ed25519PrivateKey.generate()
PUBLIC_KEY = PRIVATE_KEY.public_key()

def pack_and_secure_ticket(t_id, t_type, frm_idx, to_idx, exp_time):
    # Đóng gói 11 bytes
    payload_bytes = struct.pack(">IBBBI", t_id, t_type, frm_idx, to_idx, exp_time)
    signature = PRIVATE_KEY.sign(payload_bytes)
    data_to_encrypt = signature + payload_bytes
    
    aesgcm = AESGCM(AES_KEY)
    nonce = os.urandom(12)
    ciphertext = aesgcm.encrypt(nonce, data_to_encrypt, None)
    
    # KHÔNG DÙNG BASE64 NỮA! Trả về nguyên khối Byte Nhị Phân
    return nonce + ciphertext

def unpack_and_verify_ticket(token_bytes):
    try:
        # Token bây giờ nhận thẳng dữ liệu nhị phân (bytes) từ máy quét
        nonce, ciphertext = token_bytes[:12], token_bytes[12:]
        
        aesgcm = AESGCM(AES_KEY)
        decrypted = aesgcm.decrypt(nonce, ciphertext, None)
        
        signature, payload_bytes = decrypted[:64], decrypted[64:]
        PUBLIC_KEY.verify(signature, payload_bytes)
        
        t_id, t_type, frm_idx, to_idx, exp_time = struct.unpack(">IBBBI", payload_bytes)
        return {
            "id": t_id,
            "type": "single" if t_type == 0 else "day",
            "frm_idx": frm_idx,
            "to_idx": to_idx,
            "exp": exp_time
        }, True, "Hợp lệ"
        
    except Exception as e:
        return None, False, "Vé không hợp lệ, giả mạo hoặc sai mã hóa!"