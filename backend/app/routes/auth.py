from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
    get_jwt
)
from werkzeug.security import generate_password_hash, check_password_hash
from app import db
from app.models import User, SystemLog
from datetime import datetime

auth_bp = Blueprint('auth', __name__)

def get_client_ip():
    if request.headers.getlist("X-Forwarded-For"):
        return request.headers.getlist("X-Forwarded-For")[0].split(',')[0].strip()
    return request.remote_addr

def log_action(user_id, action, module, details=None):
    try:
        log = SystemLog(
            user_id=user_id,
            action=action,
            module=module,
            details=details,
            ip_address=get_client_ip()
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        print(f"Log error: {e}")

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({'error': '请填写完整信息'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': '用户名已存在'}), 400
    
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': '邮箱已被注册'}), 400
    
    try:
        user = User(
            username=data['username'],
            email=data['email'],
            password=generate_password_hash(data['password']),
            role='user',
            is_active=True
        )
        db.session.add(user)
        db.session.commit()
        
        log_action(user.id, '用户注册', '认证模块', f"用户名: {user.username}")
        
        return jsonify({
            'message': '注册成功',
            'user': user.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'注册失败: {str(e)}'}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'error': '请输入用户名和密码'}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not check_password_hash(user.password, data['password']):
        return jsonify({'error': '用户名或密码错误'}), 401
    
    if not user.is_active:
        return jsonify({'error': '账户已被禁用，请联系管理员'}), 403
    
    access_token = create_access_token(
        identity=user.id,
        additional_claims={'role': user.role, 'username': user.username}
    )
    
    log_action(user.id, '用户登录', '认证模块', f"用户名: {user.username}, 角色: {user.role}")
    
    return jsonify({
        'message': '登录成功',
        'access_token': access_token,
        'user': user.to_dict()
    }), 200

@auth_bp.route('/logout', methods=['POST'])
@jwt_required()
def logout():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if user:
        log_action(user.id, '用户登出', '认证模块', f"用户名: {user.username}")
    
    return jsonify({'message': '登出成功'}), 200

@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    return jsonify({'user': user.to_dict()}), 200

@auth_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    data = request.get_json()
    
    if data.get('email'):
        existing = User.query.filter_by(email=data['email']).first()
        if existing and existing.id != user.id:
            return jsonify({'error': '邮箱已被使用'}), 400
        user.email = data['email']
    
    if data.get('password'):
        if len(data['password']) < 6:
            return jsonify({'error': '密码至少6位'}), 400
        user.password = generate_password_hash(data['password'])
    
    try:
        db.session.commit()
        log_action(user.id, '更新个人信息', '认证模块', '用户更新了个人信息')
        return jsonify({
            'message': '更新成功',
            'user': user.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'更新失败: {str(e)}'}), 500

@auth_bp.route('/check-admin', methods=['GET'])
@jwt_required()
def check_admin():
    claims = get_jwt()
    is_admin = claims.get('role') == 'admin'
    return jsonify({'is_admin': is_admin}), 200
