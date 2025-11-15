from flask import Flask, send_from_directory, request, jsonify
import os, base64
import cv2
import numpy as np
import card_detection_5 as card_detec

# SHARED_PATH = "/app/shared"
# IMAGE_PATH = os.path.join(SHARED_PATH, "input.jpg")
# RESULT_PATH = os.path.join(SHARED_PATH, "result.json")

# SHARED_PATH = os.getenv("SHARED_PATH", "/app/shared")
# IMAGE_PATH = os.getenv("IMAGE_PATH", os.path.join(SHARED_PATH, "input.jpg"))
# RESULT_PATH = os.getenv("RESULT_PATH", os.path.join(SHARED_PATH, "result.json"))
# os.makedirs(SHARED_PATH, exist_ok=True)

app = Flask(__name__, static_folder='.')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB

# سرو کردن HTML
@app.route('/')
def index():
    return send_from_directory('.', 'camera.html')

# @app.route("/shared/<path:filename>")
# def shared_files(filename):
#     return send_from_directory('shared', filename)

# دریافت و ذخیره عکس
@app.route('/upload', methods=['POST'])
def upload_image():
     
    # data_url = request.form.get('image')
    data_url = request.json.get('image')
    if not data_url:
        return jsonify({"error": "No image received"}), 400

    header, encoded = data_url.split(",", 1)
    file_ext = header.split("/")[1].split(";")[0]
    data = base64.b64decode(encoded)

    # # Make sure the folder exists
    # os.makedirs("uploads", exist_ok=True)

    nparr = np.frombuffer(data, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    # cv2.imwrite(IMAGE_PATH, img)
    res = card_detec.reading_from_card(img)

    # filename = f"uploads/image.{file_ext}"
    # with open(filename, "wb") as f:
    #     f.write(data)

    return jsonify({"message": "Done!","result":res})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
