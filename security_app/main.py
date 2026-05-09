from flask import Flask, request, jsonify
import jwt
import datetime
import uuid

app = Flask(__name__)
app.config['SECRET_KEY'] = 'supersecretkey'

users = {}

@app.route('/v1/user', methods=['POST'])
def register():
    data = request.get_json()
    login = data.get('login')
    password = data.get('password')
    
    if not login or not password:
        return jsonify({'error': 'Login and password required'}), 400
    
    if login in users:
        return jsonify({'error': 'User already exists'}), 409
    
    user_id = str(uuid.uuid4())
    users[login] = {
        'id': user_id,
        'login': login,
        'password': password
    }
    
    return jsonify({'user_id': user_id, 'login': login}), 201

@app.route('/v1/token', methods=['POST'])
def get_token():
    data = request.get_json()
    login = data.get('login')
    password = data.get('password')
    
    user = users.get(login)
    if not user or user['password'] != password:
        return jsonify({'error': 'Invalid credentials'}), 401
    
    token = jwt.encode({
        'sub': login,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({'token': token}), 200

@app.route('/v1/user', methods=['GET'])
def get_user():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        login = payload['sub']
        user = users.get(login)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({'id': user['id'], 'login': user['login']}), 200
    except jwt.ExpiredSignatureError:
        return jsonify({'error': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'error': 'Invalid token'}), 401

@app.route('/v1/token/validation/', methods=['GET'])
def validate_token():
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    
    if not token:
        return jsonify({'error': 'No token provided'}), 401
    
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        return jsonify({'valid': True, 'sub': payload['sub']}), 200
    except jwt.ExpiredSignatureError:
        return jsonify({'valid': False, 'error': 'Token expired'}), 401
    except jwt.InvalidTokenError:
        return jsonify({'valid': False, 'error': 'Invalid token'}), 401

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8082)
