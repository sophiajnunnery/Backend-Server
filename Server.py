from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import flask_fs as fs
from werkzeug.utils import secure_filename
import os
 
app = Flask(__name__)
 
# Enable CORS for React frontend (adjust origins as needed, e.g., '*' for all)
CORS(app, resources={r"/*": {"origins": "http://localhost:3000"}})
 
# Configure Flask-FS (local backend by default)
app.config['FS_ROOT'] = os.path.join(os.path.dirname(__file__), 'storage')  # Directory for local files
app.config['FS_BACKEND'] = 'local'  # Change to 's3' etc. if using other backends
fs.init_app(app)
 
# Create a storage instance for files
files_storage = fs.Storage('files')
 
# Ensure the storage directory exists
if not os.path.exists(app.config['FS_ROOT']):
    os.makedirs(app.config['FS_ROOT'])
 
@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    if file:
        filename = secure_filename(file.filename)  # Secure the filename
        # Save the file to storage
        files_storage.save(file, name=filename, overwrite=True)
        return jsonify({'message': 'File uploaded successfully', 'filename': filename}), 200
 
@app.route('/files', methods=['GET'])
def list_files():
    # List all files in the storage
    file_list = list(files_storage)
    return jsonify({'files': file_list}), 200
 
@app.route('/files/<filename>', methods=['GET'])
def download_file(filename):
    if not files_storage.exists(filename):
        return jsonify({'error': 'File not found'}), 404
    # Get the full path and send the file
    file_path = files_storage.path(filename)
    return send_file(file_path, as_attachment=True)
 
@app.route('/files/<filename>', methods=['DELETE'])
def delete_file(filename):
    if not files_storage.exists(filename):
        return jsonify({'error': 'File not found'}), 404
    files_storage.delete(filename)
    return jsonify({'message': 'File deleted successfully'}), 200
 
if __name__ == '__main__':
    app.run(debug=True, port=5000)
