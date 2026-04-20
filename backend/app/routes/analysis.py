from flask import Blueprint, request, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import AnalysisRecord, BatchAnalysis, SystemLog
from app.utils import SentimentAnalyzer, save_uploaded_file, extract_texts_from_file, generate_result_csv, generate_result_excel
import os
import uuid
from datetime import datetime

analysis_bp = Blueprint('analysis', __name__)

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

@analysis_bp.route('/single', methods=['POST'])
@jwt_required()
def single_analysis():
    current_user_id = get_jwt_identity()
    data = request.get_json()
    
    if not data or not data.get('text'):
        return jsonify({'error': '请输入要分析的文本'}), 400
    
    text = data.get('text', '').strip()
    
    if not text:
        return jsonify({'error': '文本不能为空'}), 400
    
    result = SentimentAnalyzer.analyze(text)
    
    try:
        record = AnalysisRecord(
            user_id=current_user_id,
            text=text,
            sentiment=result['sentiment'],
            confidence=result['confidence'],
            analysis_type='single'
        )
        db.session.add(record)
        db.session.commit()
        
        log_action(current_user_id, '单文本分析', '分析模块', f"文本长度: {len(text)}")
        
        sentiment_cn = {
            'positive': '积极',
            'negative': '消极',
            'neutral': '中性'
        }
        
        return jsonify({
            'message': '分析成功',
            'result': {
                'text': text,
                'sentiment': result['sentiment'],
                'sentiment_cn': sentiment_cn.get(result['sentiment'], '未知'),
                'confidence': round(result['confidence'] * 100, 2),
                'sentiment_score': result.get('sentiment_score', 0.5),
                'positive_words': result['positive_words'],
                'negative_words': result['negative_words'],
                'text_length': result['text_length']
            },
            'record_id': record.id
        }), 200
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'保存记录失败: {str(e)}'}), 500

@analysis_bp.route('/batch/upload', methods=['POST'])
@jwt_required()
def batch_upload():
    current_user_id = get_jwt_identity()
    
    if 'file' not in request.files:
        return jsonify({'error': '请选择要上传的文件'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': '请选择有效文件'}), 400
    
    upload_folder = request.app.config['UPLOAD_FOLDER']
    file_path, batch_id, original_filename = save_uploaded_file(file, upload_folder)
    
    if not file_path:
        return jsonify({'error': '不支持的文件格式，请上传TXT、CSV或Excel文件'}), 400
    
    file_type = file_path.rsplit('.', 1)[1].lower() if '.' in file_path else 'txt'
    
    try:
        texts = extract_texts_from_file(file_path, file_type)
        
        if not texts:
            if os.path.exists(file_path):
                os.remove(file_path)
            return jsonify({'error': '文件中未找到有效的文本内容'}), 400
        
        batch = BatchAnalysis(
            batch_id=batch_id,
            user_id=current_user_id,
            filename=original_filename,
            file_type=file_type,
            total_count=len(texts),
            status='processing'
        )
        db.session.add(batch)
        db.session.commit()
        
        batch_results = SentimentAnalyzer.batch_analyze(texts)
        
        positive_count = batch_results['summary']['positive']
        negative_count = batch_results['summary']['negative']
        neutral_count = batch_results['summary']['neutral']
        
        for result in batch_results['results']:
            record = AnalysisRecord(
                user_id=current_user_id,
                text=result['text'],
                sentiment=result['sentiment'],
                confidence=result['confidence'],
                analysis_type='batch',
                batch_id=batch_id
            )
            db.session.add(record)
        
        batch.positive_count = positive_count
        batch.negative_count = negative_count
        batch.neutral_count = neutral_count
        batch.status = 'completed'
        db.session.commit()
        
        log_action(current_user_id, '批量分析', '分析模块', f"文件: {original_filename}, 数量: {len(texts)}")
        
        return jsonify({
            'message': '批量分析完成',
            'batch_id': batch_id,
            'summary': batch_results['summary'],
            'filename': original_filename
        }), 200
    
    except Exception as e:
        db.session.rollback()
        if os.path.exists(file_path):
            os.remove(file_path)
        return jsonify({'error': f'批量分析失败: {str(e)}'}), 500

@analysis_bp.route('/batch/<batch_id>', methods=['GET'])
@jwt_required()
def get_batch_result(batch_id):
    current_user_id = get_jwt_identity()
    
    batch = BatchAnalysis.query.filter_by(batch_id=batch_id, user_id=current_user_id).first()
    
    if not batch:
        return jsonify({'error': '批次记录不存在'}), 404
    
    records = AnalysisRecord.query.filter_by(batch_id=batch_id, user_id=current_user_id).all()
    
    sentiment_cn = {
        'positive': '积极',
        'negative': '消极',
        'neutral': '中性'
    }
    
    results = []
    for record in records:
        results.append({
            'id': record.id,
            'text': record.text,
            'sentiment': record.sentiment,
            'sentiment_cn': sentiment_cn.get(record.sentiment, '未知'),
            'confidence': round(record.confidence * 100, 2),
            'created_at': record.created_at.strftime('%Y-%m-%d %H:%M:%S') if record.created_at else None
        })
    
    return jsonify({
        'batch': batch.to_dict(),
        'results': results,
        'distribution': {
            'positive': batch.positive_count,
            'negative': batch.negative_count,
            'neutral': batch.neutral_count
        }
    }), 200

@analysis_bp.route('/batch/<batch_id>/download', methods=['GET'])
@jwt_required()
def download_batch_result(batch_id):
    current_user_id = get_jwt_identity()
    
    batch = BatchAnalysis.query.filter_by(batch_id=batch_id, user_id=current_user_id).first()
    
    if not batch:
        return jsonify({'error': '批次记录不存在'}), 404
    
    records = AnalysisRecord.query.filter_by(batch_id=batch_id, user_id=current_user_id).all()
    
    sentiment_cn = {
        'positive': '积极',
        'negative': '消极',
        'neutral': '中性'
    }
    
    results = []
    for record in records:
        results.append({
            'text': record.text,
            'sentiment': record.sentiment,
            'sentiment_cn': sentiment_cn.get(record.sentiment, '未知'),
            'confidence': record.confidence,
            'positive_words': [],
            'negative_words': []
        })
    
    upload_folder = request.app.config['UPLOAD_FOLDER']
    output_filename = f"result_{batch_id}.xlsx"
    output_path = os.path.join(upload_folder, output_filename)
    
    try:
        generate_result_excel(results, output_path)
        
        return send_file(
            output_path,
            as_attachment=True,
            download_name=f"情感分析结果_{batch.filename.rsplit('.', 1)[0]}.xlsx",
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    except Exception as e:
        return jsonify({'error': f'生成下载文件失败: {str(e)}'}), 500
    finally:
        if os.path.exists(output_path):
            os.remove(output_path)

@analysis_bp.route('/statistics', methods=['GET'])
@jwt_required()
def get_statistics():
    current_user_id = get_jwt_identity()
    
    total_records = AnalysisRecord.query.filter_by(user_id=current_user_id).count()
    positive_count = AnalysisRecord.query.filter_by(user_id=current_user_id, sentiment='positive').count()
    negative_count = AnalysisRecord.query.filter_by(user_id=current_user_id, sentiment='negative').count()
    neutral_count = AnalysisRecord.query.filter_by(user_id=current_user_id, sentiment='neutral').count()
    
    recent_records = AnalysisRecord.query.filter_by(
        user_id=current_user_id
    ).order_by(AnalysisRecord.created_at.desc()).limit(10).all()
    
    sentiment_cn = {
        'positive': '积极',
        'negative': '消极',
        'neutral': '中性'
    }
    
    recent_data = []
    for record in recent_records:
        recent_data.append({
            'id': record.id,
            'text': record.text[:50] + '...' if len(record.text) > 50 else record.text,
            'sentiment': record.sentiment,
            'sentiment_cn': sentiment_cn.get(record.sentiment, '未知'),
            'confidence': round(record.confidence * 100, 2),
            'created_at': record.created_at.strftime('%Y-%m-%d %H:%M:%S') if record.created_at else None
        })
    
    return jsonify({
        'total': total_records,
        'positive': positive_count,
        'negative': negative_count,
        'neutral': neutral_count,
        'positive_rate': round(positive_count / total_records * 100, 2) if total_records > 0 else 0,
        'negative_rate': round(negative_count / total_records * 100, 2) if total_records > 0 else 0,
        'neutral_rate': round(neutral_count / total_records * 100, 2) if total_records > 0 else 0,
        'recent_records': recent_data
    }), 200
