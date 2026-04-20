from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, get_jwt
from app import db
from app.models import AnalysisRecord, BatchAnalysis, SystemLog, User
from datetime import datetime, timedelta

history_bp = Blueprint('history', __name__)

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

@history_bp.route('/records', methods=['GET'])
@jwt_required()
def get_records():
    current_user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    sentiment = request.args.get('sentiment', None)
    analysis_type = request.args.get('analysis_type', None)
    start_date = request.args.get('start_date', None)
    end_date = request.args.get('end_date', None)
    
    query = AnalysisRecord.query.filter_by(user_id=current_user_id)
    
    if sentiment:
        query = query.filter(AnalysisRecord.sentiment == sentiment)
    
    if analysis_type:
        query = query.filter(AnalysisRecord.analysis_type == analysis_type)
    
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
        records.append({
            'id': record.id,
            'text': record.text[:50] + '...' if len(record.text) > 50 else record.text,
            'full_text': record.text,
            'sentiment': record.sentiment,
            'sentiment_cn': sentiment_cn.get(record.sentiment, '未知'),
            'confidence': round(record.confidence * 100, 2),
            'analysis_type': record.analysis_type,
            'batch_id': record.batch_id,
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

@history_bp.route('/records/<int:record_id>', methods=['GET'])
@jwt_required()
def get_record_detail(record_id):
    current_user_id = get_jwt_identity()
    
    record = AnalysisRecord.query.filter_by(id=record_id, user_id=current_user_id).first()
    
    if not record:
        return jsonify({'error': '记录不存在'}), 404
    
    sentiment_cn = {
        'positive': '积极',
        'negative': '消极',
        'neutral': '中性'
    }
    
    return jsonify({
        'id': record.id,
        'text': record.text,
        'sentiment': record.sentiment,
        'sentiment_cn': sentiment_cn.get(record.sentiment, '未知'),
        'confidence': round(record.confidence * 100, 2),
        'analysis_type': record.analysis_type,
        'batch_id': record.batch_id,
        'created_at': record.created_at.strftime('%Y-%m-%d %H:%M:%S') if record.created_at else None
    }), 200

@history_bp.route('/records/<int:record_id>', methods=['DELETE'])
@jwt_required()
def delete_record(record_id):
    current_user_id = get_jwt_identity()
    
    record = AnalysisRecord.query.filter_by(id=record_id, user_id=current_user_id).first()
    
    if not record:
        return jsonify({'error': '记录不存在'}), 404
    
    try:
        db.session.delete(record)
        db.session.commit()
        log_action(current_user_id, '删除记录', '历史记录模块', f"记录ID: {record_id}")
        return jsonify({'message': '删除成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'删除失败: {str(e)}'}), 500

@history_bp.route('/records', methods=['DELETE'])
@jwt_required()
def clear_records():
    current_user_id = get_jwt_identity()
    
    try:
        AnalysisRecord.query.filter_by(user_id=current_user_id).delete()
        BatchAnalysis.query.filter_by(user_id=current_user_id).delete()
        db.session.commit()
        log_action(current_user_id, '清空记录', '历史记录模块', '清空了所有分析记录')
        return jsonify({'message': '清空成功'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'清空失败: {str(e)}'}), 500

@history_bp.route('/batches', methods=['GET'])
@jwt_required()
def get_batches():
    current_user_id = get_jwt_identity()
    
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    query = BatchAnalysis.query.filter_by(user_id=current_user_id).order_by(
        BatchAnalysis.created_at.desc()
    )
    
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    batches = []
    for batch in pagination.items:
        batches.append({
            'id': batch.id,
            'batch_id': batch.batch_id,
            'filename': batch.filename,
            'file_type': batch.file_type,
            'total_count': batch.total_count,
            'positive_count': batch.positive_count,
            'negative_count': batch.negative_count,
            'neutral_count': batch.neutral_count,
            'status': batch.status,
            'created_at': batch.created_at.strftime('%Y-%m-%d %H:%M:%S') if batch.created_at else None
        })
    
    return jsonify({
        'batches': batches,
        'pagination': {
            'page': pagination.page,
            'per_page': pagination.per_page,
            'total': pagination.total,
            'pages': pagination.pages
        }
    }), 200

@history_bp.route('/trend', methods=['GET'])
@jwt_required()
def get_trend():
    current_user_id = get_jwt_identity()
    
    days = request.args.get('days', 7, type=int)
    
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)
    
    records = AnalysisRecord.query.filter(
        AnalysisRecord.user_id == current_user_id,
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

@history_bp.route('/word-frequency', methods=['GET'])
@jwt_required()
def get_word_frequency():
    current_user_id = get_jwt_identity()
    
    from app.utils import SentimentAnalyzer
    
    records = AnalysisRecord.query.filter_by(user_id=current_user_id).order_by(
        AnalysisRecord.created_at.desc()
    ).limit(100).all()
    
    positive_texts = [r.text for r in records if r.sentiment == 'positive']
    negative_texts = [r.text for r in records if r.sentiment == 'negative']
    
    positive_words = SentimentAnalyzer.get_word_frequency(positive_texts, top_n=30)
    negative_words = SentimentAnalyzer.get_word_frequency(negative_texts, top_n=30)
    
    return jsonify({
        'positive_words': [{'word': w, 'count': c} for w, c in positive_words],
        'negative_words': [{'word': w, 'count': c} for w, c in negative_words]
    }), 200
