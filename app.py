from flask import Flask, render_template, request, jsonify
from pyzbar.pyzbar import decode
from PIL import Image
import ticket_logic

app = Flask(__name__)

@app.route('/')
def index():
    stations_data =[{"idx": i, "name": name} for i, name in enumerate(ticket_logic.STATIONS)]
    return render_template('index.html', stations=stations_data)

@app.route('/api/generate', methods=['POST'])
def api_generate():
    data = request.json
    t_info, qr_base64, raw_token = ticket_logic.generate_ticket(
        data['type'], int(data.get('frm_idx', 0)), int(data.get('to_idx', 0))
    )
    # Gửi raw_token về cho Frontend hiển thị
    return jsonify({
        "info": t_info, 
        "qr_img": f"data:image/png;base64,{qr_base64}",
        "raw_token": raw_token 
    })

@app.route('/api/validate', methods=['POST'])
def api_validate():
    gate = request.form.get('gate')
    station_idx = int(request.form.get('station_idx'))
    
    token = None
    # 1. Nếu dán ảnh QR
    if 'image' in request.files:
        img = Image.open(request.files['image'])
        decoded_objects = decode(img)
        if not decoded_objects: 
            return jsonify({"status": "error", "msg": "Không đọc được QR Code!"})
        token = decoded_objects[0].data.decode('utf-8')
    # 2. Nếu dán text trực tiếp (Dùng để demo hacker thay đổi dữ liệu vé)
    elif 'raw_token' in request.form:
        token = request.form.get('raw_token').strip()
        
    if not token:
        return jsonify({"status": "error", "msg": "Không có dữ liệu vé!"})

    success, msg = ticket_logic.check_gate(token, station_idx, gate)
    return jsonify({"status": "success" if success else "error", "msg": msg})

if __name__ == '__main__':
    app.run(debug=True, port=5000)