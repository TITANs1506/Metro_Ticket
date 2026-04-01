from flask import Flask, render_template, request, jsonify
from PIL import Image

# THAY MẮT ĐỌC PYZBAR BẰNG ZXING-CPP (Đọc Binary cực mạnh)
import zxingcpp 
import ticket_logic

app = Flask(__name__)

@app.route('/')
def index():
    stations_data =[{"idx": i, "name": name} for i, name in enumerate(ticket_logic.STATIONS)]
    return render_template('index.html', stations=stations_data)

@app.route('/api/generate', methods=['POST'])
def api_generate():
    data = request.json
    t_info, qr_valid, qr_fake = ticket_logic.generate_ticket(
        data['type'], int(data.get('frm_idx', 0)), int(data.get('to_idx', 0))
    )
    return jsonify({
        "info": t_info, 
        "qr_valid": f"data:image/png;base64,{qr_valid}",
        "qr_fake": f"data:image/png;base64,{qr_fake}"
    })

@app.route('/api/validate', methods=['POST'])
def api_validate():
    gate = request.form.get('gate')
    station_idx = int(request.form.get('station_idx'))
    
    if 'image' not in request.files:
        return jsonify({"status": "error", "msg": "Không có ảnh QR Code!"})

    # Đọc ảnh QR
    img = Image.open(request.files['image'])
    
    # Dùng ZXing để quét
    results = zxingcpp.read_barcodes(img)
    
    if len(results) == 0: 
        return jsonify({"status": "error", "msg": "Không quét được mã QR!"})

    # LẤY TRỰC TIẾP LUỒNG BYTES NHỊ PHÂN TỪ ẢNH (Không dùng chuỗi Text)
    # Thuộc tính .bytes của zxing trả về nguyên gốc không sợ bị cắt bởi \x00
    token_bytes = results[0].bytes 

    # Đưa vào giải mã AES & Xác thực chữ ký Ed255519
    success, msg = ticket_logic.check_gate(token_bytes, station_idx, gate)
    
    return jsonify({"status": "success" if success else "error", "msg": msg})

if __name__ == '__main__':
    app.run(host="0.0.0.0", debug=True, port=5000)
