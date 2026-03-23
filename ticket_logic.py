import time
import qrcode
import io
import base64
from crypto_core import pack_and_secure_ticket, unpack_and_verify_ticket

STATIONS =[
    "Cát Linh", "La Thành", "Thái Hà", "Láng", "Thượng Đình", 
    "Vành Đai 3", "Phùng Khoang", "Văn Quán", "Hà Đông", "La Khê", "Văn Khê", "Yên Nghĩa"
]

TICKET_STATE_DB = {}
current_id_counter = 1000

def generate_ticket(ticket_type, frm_idx, to_idx):
    global current_id_counter
    current_id_counter += 1
    t_id = current_id_counter
    
    now = int(time.time())
    if ticket_type == 'single':
        t_type_int = 0
        exp = now + 3600 * 2
        TICKET_STATE_DB[t_id] = "ISSUED"
    else: 
        t_type_int = 1
        exp = now + 86400 * 1
        frm_idx, to_idx = 0

    # 1. Lấy Raw Bytes chuẩn toán học (KHÔNG DÙNG BASE64)
    raw_bytes_token = pack_and_secure_ticket(t_id, t_type_int, frm_idx, to_idx, exp)
    
    # --- TẠO VÉ THẬT (Chế độ Pure Binary) ---
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=8, border=4)
    qr.add_data(raw_bytes_token, optimize=0) # Optimize=0 Ép nhét Bytes thô vào QR
    qr.make(fit=True)
    buf = io.BytesIO()
    qr.make_image(fill_color="black", back_color="white").save(buf, format="PNG")
    qr_valid_b64 = base64.b64encode(buf.getvalue()).decode('utf-8')
    
    # --- TẠO VÉ GIẢ (Demo Hack) ---
    hacked_bytes = bytearray(raw_bytes_token)
    hacked_bytes[-1] ^= 0xFF # Lật 1 bit cuối cùng
    
    qr_fake = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=8, border=4)
    qr_fake.add_data(bytes(hacked_bytes), optimize=0)
    qr_fake.make(fit=True)
    buf_fake = io.BytesIO()
    qr_fake.make_image(fill_color="black", back_color="white").save(buf_fake, format="PNG")
    qr_fake_b64 = base64.b64encode(buf_fake.getvalue()).decode('utf-8')

    return {"id": t_id, "type": ticket_type, "exp": exp}, qr_valid_b64, qr_fake_b64

def check_gate(token_bytes, current_station_idx, gate_type):
    t_data, is_valid, msg = unpack_and_verify_ticket(token_bytes)
    if not is_valid: return False, msg
    
    t_data['frm_name'] = STATIONS[t_data['frm_idx']] if t_data['type'] == 'single' else 'ALL'
    t_data['to_name'] = STATIONS[t_data['to_idx']] if t_data['type'] == 'single' else 'ALL'

    if int(time.time()) > t_data['exp']: return False, "Vé đã hết thời gian sử dụng!"

    if t_data['type'] == 'single':
        t_id = t_data['id']
        state = TICKET_STATE_DB.get(t_id, "UNKNOWN")

        if gate_type == 'entry':
            if state != "ISSUED": return False, f"Lỗi: Vé đã được quẹt vào trước đó!"
            if current_station_idx != t_data['frm_idx']: return False, f"Sai ga đi. Vé này chỉ được vào ở ga {STATIONS[t_data['frm_idx']]}"
            TICKET_STATE_DB[t_id] = "ENTERED"
            return True, "✅ Quẹt CỔNG VÀO thành công!"

        elif gate_type == 'exit':
            if state == "ISSUED": return False, "Lỗi: Vé chưa từng quẹt Cổng Vào!"
            if state == "USED": return False, "Lỗi: Vé đã được sử dụng. Vé bị thu hồi!"
            if current_station_idx != t_data['to_idx']: return False, f"Sai ga đến. Vé chỉ được phép ra ở ga {STATIONS[t_data['to_idx']]}"
            TICKET_STATE_DB[t_id] = "USED"
            return True, "✅ Quẹt CỔNG RA thành công. Vé đã được thu hồi!"

    if t_data['type'] == 'day':
        return True, f"✅ Qua cổng {gate_type.upper()} thành công (Vé Ngày)!"