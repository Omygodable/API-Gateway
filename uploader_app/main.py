from flask import Flask, request, jsonify
from minio import Minio
import uuid
import os
from PIL import Image
import io

app = Flask(__name__)

minio_client = Minio(
    os.getenv('MINIO_ENDPOINT', 'minio:9000'),
    access_key=os.getenv('MINIO_ACCESS_KEY', 'minioadmin'),
    secret_key=os.getenv('MINIO_SECRET_KEY', 'minioadmin'),
    secure=False
)

bucket_name = 'images'
if not minio_client.bucket_exists(bucket_name):
    minio_client.make_bucket(bucket_name)

@app.route('/v1/upload', methods=['POST'])
def upload_file():
    if not request.data:
        return jsonify({'error': 'No file provided'}), 400
    
    try:
        file_id = str(uuid.uuid4())
        filename = f"{file_id}.jpg"
        
        img = Image.open(io.BytesIO(request.data))
        img.thumbnail((800, 800))
        
        buffer = io.BytesIO()
        img.save(buffer, format='JPEG', quality=85)
        buffer.seek(0)
        
        minio_client.put_object(
            bucket_name,
            filename,
            buffer,
            length=buffer.getbuffer().nbytes,
            content_type='image/jpeg'
        )
        
        return jsonify({
            'file_id': file_id,
            'url': f'/v1/images/{filename}',
            'message': 'File uploaded and compressed successfully'
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8081)
