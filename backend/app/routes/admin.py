from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models import User, AnalysisRecord, BatchAnalysis, SystemLog
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash
import os

admin_bp = Blueprint('admin', __name__)

def admin_required(fn):
    def wrapper(*args, **kwargs):
        claims = get_jwt()
        if claims.get('role') != 'admin':
            return jsonify({'error': '需要管理员权限'}), 403
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return jwt_required()(wrapper)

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

@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    current_user_id = get_jwt_identity()
    
    total_users = User.query.count()
    active_users = User.query.filter_by(is_active=True).count()
    
    total_analyses = AnalysisRecord.query.count()
    positive_analyses = AnalysisRecord.query.filter_by(sentiment='positive').count()
    negative_analyses = AnalysisRecord.query.filter_by(sentiment='negative').count()
    neutral_analyses = AnalysisRecord.query.filter_by(sentiment='neutral').count()
    
    today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    tomorrow = today + timedelta(days=1)
    
    today_analyses = AnalysisRecord.query.filter(
        AnalysisRecord.created_at >= today,
        AnalysisRecord.created_at < tomorrow
    ).count()
    
    today_users = User.query.filter(
        User.created_at >= today,
        User.created_at < tomorrow
    ).count()
    
    recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
    recent_analyses = AnalysisRecord.query.order_by(AnalysisRecord.created_at.desc()).limit(10).all()
    
    sentiment_cn = {
        'positive': '积极',
        'negative': '消极',
        'neutral': '中性'
    }
    
    return jsonify({
        'statistics': {
            'total_users': total_users,
            'active_users': active_users,
            'total_analyses': total_analyses,
            'positive_analyses': positive_analyses,
            'negative_analyses': negative_analyses,
            'neutral_analyses': neutral_analyses,
            'today_analyses': today_analyses,
            'today_users': today_users,
            'positive_rate': round(positive_analyses / total_analyses * 100, 2) if total_analyses > 0 else 0
        },
        'recent_users': [u.to_dict() for u in recent_users],
        'recent_analyses': [{
            'id': a.id,
            'user_id': a.user_id,
            'text': a.text[:30] + '...' if len(a.text) > 30 else a.text,
            'sentiment': a.sentiment,
            'sentiment_cn': sentiment_cn.get(a.sentiment, '未知'),
            'confidence': round(a.confidence * 100, 2),
            'created_at': a.created_at.strftime('%Y-%m-%d %H:%M:%S') if a.created_at else None
        } for a in recent_analyses]
    }), 200

@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_users():
    current_user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', None)
    role = request.args.get('role', None)
    is_active = request.args.get('is_active', None)
    
    query = User.query
    
    if search:
        query = query.filter(
            User.username.contains(search) | User.email.contains(search)
        )
    
    if role:
        query = query.filter(User.role == role)
    
    if is_active is not None:
        query = query.filter(User.is_active == (is_active.lower() == 'true'))
    
    query = query.order_by(User.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    users = []
    for user in pagination.items:
        user_dict = user.to_dict()
        user_dict['analysis_count'] = AnalysisRecord.query.filter_by(user_id=user.id).count()
        users.append(user_dict)
    
    return jsonify({
        'users': users,
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages
        }
    }), 200

@admin_bp.route('/users/<int:user_id>', methods=['GET'])
@admin_required
def get_user_detail(user_id):
    current_user_id = get_jwt_identity()
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    user_dict = user.to_dict()
    user_dict['analysis_count'] = AnalysisRecord.query.filter_by(user_id=user_id).count()
    user_dict['batch_count'] = BatchAnalysis.query.filter_by(user_id=user_id).count()
    
    return jsonify({'user': user_dict}), 200

@admin_bp.route('/users/<int:user_id>/toggle-status', methods=['POST'])
@admin_required
def toggle_user_status(user_id):
    current_user_id = get_jwt_identity()
    
    if user_id == current_user_id:
        return jsonify({'error': '不能禁用自己的账户'}), 400
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    user.is_active = not user.is_active
    
    try:
        db.session.commit()
        log_action(current_user_id, '切换用户状态', '用户管理', f"用户ID: {user_id}, 状态: {'启用' if user.is_active else '禁用'}")
        return jsonify({
            'message': f"用户已{'启用' if user.is_active else '禁用'}",
            'user': user.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'操作失败: {str(e)}'}), 500

@admin_bp.route('/users/<int:user_id>/change-role', methods=['POST'])
@admin_required
def change_user_role(user_id):
    current_user_id = get_jwt_identity()
    
    data = request.get_json()
    new_role = data.get('role')
    
    if new_role not in ['user', 'admin']:
        return jsonify({'error': '无效的角色'}), 400
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    old_role = user.role
    user.role = new_role
    
    try:
        db.session.commit()
        log_action(current_user_id, '修改用户角色', '用户管理', f"用户ID: {user_id}, 原角色: {old_role}, 新角色: {new_role}")
        return jsonify({
            'message': '角色已修改',
            'user': user.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'操作失败: {str(e)}'}), 500

@admin_bp.route('/users/<int:user_id>/reset-password', methods=['POST'])
@admin_required
def reset_user_password(user_id):
    current_user_id = get_jwt_identity()
    
    default_password = '123456'
    
    user = User.query.get(user_id)
    
    if not user:
        return jsonify({'error': '用户不存在'}), 404
    
    user.password = generate_password_hash(default_password)
    
    try:
        db.session.commit()
        log_action(current_user_id, '重置用户密码', '用户管理', f"用户ID: {user_id}")
        return jsonify({
            'message': f'密码已重置为: {default_password}',
            'user': user.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'操作失败: {str(e)}'}), 500

@admin_bp.route('/analyses', methods=['GET'])
@admin_required
def get_all_analyses():
    current_user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    sentiment = request.args.get('sentiment', None)
    user_id = request.args.get('user_id', None)
    start_date = request.args.get('start_date', None)
    end_date = request.args.get('end_date', None)
    
    query = AnalysisRecord.query
    
    if sentiment:
        query = query.filter(AnalysisRecord.sentiment == sentiment)
    
    if user_id:
        query = query.filter(AnalysisRecord.user_id == user_id)
    
    if start_date:
        try:
            start = datetime.strptime(start_date, '%Y-%m-%d')
            query = query.filter(AnalysisRecord.created_at >= start)
        except:
            pass
    
    if end_date:
        try:
            end = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1)
            query = query.filter(AnalysisRecord.created_at < end)
        except:
            pass
    
    query = query.order_by(AnalysisRecord.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    sentiment_cn = {
        'positive': '积极',
        'negative': '消极',
        'neutral': '中性'
    }
    
    records = []
    for record in pagination.items:
        user = User.query.get(record.user_id)
        records.append({
            'id': record.id,
            'user_id': record.user_id,
            'username': user.username if user else '未知用户',
            'text': record.text[:50] + '...' if len(record.text) > 50 else record.text,
            'sentiment': record.sentiment,
            'sentiment_cn': sentiment_cn.get(record.sentiment, '未知'),
            'confidence': round(record.confidence * 100, 2),
            'analysis_type': record.analysis_type,
            'created_at': record.created_at.strftime('%Y-%m-%d %H:%M:%S') if record.created_at else None
        })
    
    return jsonify({
        'records': records,
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages
        }
    }), 200

@admin_bp.route('/logs', methods=['GET'])
@admin_required
def get_logs():
    current_user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    module = request.args.get('module', None)
    action = request.args.get('action', None)
    
    query = SystemLog.query
    
    if module:
        query = query.filter(SystemLog.module == module)
    
    if action:
        query = query.filter(SystemLog.action == action)
    
    query = query.order_by(SystemLog.created_at.desc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    logs = []
    for log in pagination.items:
        user = User.query.get(log.user_id)
        logs.append({
            'id': log.id,
            'user_id': log.user_id,
            'username': user.username if user else '系统',
            'action': log.action,
            'module': log.module,
            'details': log.details,
            'ip_address': log.ip_address,
            'created_at': log.created_at.strftime('%Y-%m-%d %H:%M:%S') if log.created_at else None
        })
    
    return jsonify({
        'logs': logs,
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages
        }
    }), 200

@admin_bp.route('/statistics/trend', methods=['GET'])
@admin_required
def get_global_trend():
    current_user_id = get_jwt_identity()
    
    days = request.args.get('days', 30, type=int)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    records = AnalysisRecord.query.filter(
        AnalysisRecord.created_at >= start_date,
        AnalysisRecord.created_at <= end_date
    ).order_by(AnalysisRecord.created_at).all()
    
    daily_data = {}
    for record in records:
        date_key = record.created_at.strftime('%Y-%m-%d')
        if date_key not in daily_data:
            daily_data[date_key] = {
                'date': date_key,
                'positive': 0,
                'negative': 0,
                'neutral': 0,
                'total': 0
            }
        
        daily_data[date_key][record.sentiment] += 1
        daily_data[date_key]['total'] += 1
    
    trend_data = sorted(daily_data.values(), key=lambda x: x['date'])
    
    return jsonify({
        'trend': trend_data,
        'days': days
    }), 200

@admin_bp.route('/clean-data', methods=['POST'])
@admin_required
def clean_data():
    current_user_id = get_jwt_identity()
    
    data = request.get_json()
    clean_type = data.get('type')
    days = data.get('days', 30)
    
    if clean_type not in ['logs', 'analyses', 'all']:
        return jsonify({'error': '无效的清理类型'}), 400
    
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    try:
        if clean_type in ['logs', 'all']:
            SystemLog.query.filter(SystemLog.created_at < cutoff_date).delete()
        
        if clean_type in ['analyses', 'all']:
            AnalysisRecord.query.filter(AnalysisRecord.created_at < cutoff_date).delete()
            BatchAnalysis.query.filter(BatchAnalysis.created_at < cutoff_date).delete()
        
        db.session.commit()
        
        log_action(current_user_id, '数据清理', '系统管理', f"清理类型: {clean_type}, 清理天数: {days}")
        
        return jsonify({'message': '数据清理完成'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'清理失败: {str(e)}'}), 500
