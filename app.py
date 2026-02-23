import os
import json
import datetime
from flask import Flask, request, jsonify, send_file, render_template
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Конфигурация
app.config['UPLOAD_FOLDER'] = 'storage'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx'}

# хранения метаданных
METADATA_FILE = os.path.join(app.config['UPLOAD_FOLDER'], 'metadata.json')

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_metadata():
    """Загружает метаданные из JSON-файла"""
    if os.path.exists(METADATA_FILE):
        with open(METADATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_metadata(metadata):
    """Сохраняет метаданные в JSON-файл"""
    with open(METADATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, ensure_ascii=False, indent=2)

@app.route('/')
def index():
    try:
        return render_template('index.html')
    except:
        return "<h1>Добро пожаловать в облачное хранилище!</h1><p>Используйте /upload для загрузки, /list для списка файлов, /files/&lt;имя&gt; для скачивания.</p>"

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        
        full_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        file.save(full_path)
        
        metadata = load_metadata()
        file_stat = os.stat(full_path)
        metadata[filename] = {
            'size': file_stat.st_size,
            'upload_time': datetime.datetime.now().isoformat(),

        }
        save_metadata(metadata)
        
        return jsonify({'message': f'File {filename} uploaded successfully', 'filename': filename}), 201
    else:
        return jsonify({'error': 'File type not allowed'}), 400

@app.route('/list', methods=['GET'])
def list_files():
    metadata = load_metadata()
    files_info = []
    for fname, meta in metadata.items():
        files_info.append({
            'filename': fname,
            'size': meta['size'],
            'upload_time': meta['upload_time']
        })
    return jsonify(files_info)

@app.route('/files/<filename>', methods=['GET'])
def download_file(filename):

    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    if os.path.exists(file_path) and os.path.isfile(file_path):
        return send_file(file_path, as_attachment=True)
    else:
        return jsonify({'error': 'File not found'}), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)