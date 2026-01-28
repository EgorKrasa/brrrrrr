import os
import json
from datetime import datetime
from flask import Flask, request, jsonify, send_from_directory, render_template

app = Flask(__name__)

# ===== настройки =====
PORT = int(os.getenv("APP_PORT", 8000))
STORAGE_DIR = os.getenv("STORAGE_DIR", "storage")
METADATA_FILE = "metadata.json"

os.makedirs(STORAGE_DIR, exist_ok=True)

# ===== helpers =====
def load_metadata():
    if not os.path.exists(METADATA_FILE):
        return {}
    with open(METADATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_metadata(data):
    with open(METADATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ===== routes =====
@app.route("/")
def index():
    return "Ку это облачное файловое хранилище)"

@app.route("/upload", methods=["GET", "POST"])
def upload_file():
    if request.method == "GET":
        return render_template("upload.html")

    if "file" not in request.files:
        return {"error": "Файл не найден"}, 400

    file = request.files["file"]
    if file.filename == "":
        return {"error": "Пустое имя файла"}, 400

    date_folder = datetime.now().strftime("%Y-%m-%d")
    folder_path = os.path.join(STORAGE_DIR, date_folder)
    os.makedirs(folder_path, exist_ok=True)

    file_path = os.path.join(folder_path, file.filename)
    file.save(file_path)

    metadata = load_metadata()
    metadata[file.filename] = {
        "size": os.path.getsize(file_path),
        "uploaded_at": datetime.now().isoformat(),
        "path": f"{date_folder}/{file.filename}"
    }
    save_metadata(metadata)

    return {"message": "Файл загружен"}

@app.route("/list")
def list_files():
    return jsonify(load_metadata())

@app.route("/files/<filename>")
def download_file(filename):
    metadata = load_metadata()
    if filename not in metadata:
        return {"error": "Файл не найден"}, 404

    path = metadata[filename]["path"]
    directory, file = os.path.split(path)
    return send_from_directory(
        os.path.join(STORAGE_DIR, directory),
        file,
        as_attachment=True
    )

# ===== run =====
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=PORT)
