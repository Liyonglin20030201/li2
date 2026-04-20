import pandas as pd
import os
from werkzeug.utils import secure_filename
import uuid

ALLOWED_EXTENSIONS = {'txt', 'csv', 'xlsx', 'xls'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_file_type(filename):
    if '.' in filename:
        return filename.rsplit('.', 1)[1].lower()
    return None

def save_uploaded_file(file, upload_folder):
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        batch_id = str(uuid.uuid4())
        ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else 'txt'
        new_filename = f"{batch_id}.{ext}"
        file_path = os.path.join(upload_folder, new_filename)
        file.save(file_path)
        return file_path, batch_id, filename
    return None, None, None

def extract_texts_from_file(file_path, file_type):
    texts = []
    
    try:
        if file_type == 'txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
                texts = [line.strip() for line in lines if line.strip()]
        
        elif file_type == 'csv':
            df = pd.read_csv(file_path, encoding='utf-8')
            texts = []
            for col in df.columns:
                if df[col].dtype == 'object':
                    texts.extend(df[col].dropna().astype(str).tolist())
        
        elif file_type in ['xlsx', 'xls']:
            df = pd.read_excel(file_path)
            texts = []
            for col in df.columns:
                if df[col].dtype == 'object':
                    texts.extend(df[col].dropna().astype(str).tolist())
        
        texts = [t for t in texts if t and len(t.strip()) > 0]
        
    except Exception as e:
        print(f"Error reading file: {e}")
        texts = []
    
    return texts

def generate_result_csv(results, output_path):
    data = []
    for idx, result in enumerate(results):
        data.append({
            '序号': idx + 1,
            '文本': result['text'],
            '情感倾向': {
                'positive': '积极',
                'negative': '消极',
                'neutral': '中性'
            }.get(result['sentiment'], '未知'),
            '置信度': f"{round(result['confidence'] * 100, 2)}%",
            '正面关键词': ','.join(result['positive_words']) if result['positive_words'] else '',
            '负面关键词': ','.join(result['negative_words']) if result['negative_words'] else ''
        })
    
    df = pd.DataFrame(data)
    df.to_csv(output_path, index=False, encoding='utf-8-sig')
    return output_path

def generate_result_excel(results, output_path):
    data = []
    for idx, result in enumerate(results):
        data.append({
            '序号': idx + 1,
            '文本': result['text'],
            '情感倾向': {
                'positive': '积极',
                'negative': '消极',
                'neutral': '中性'
            }.get(result['sentiment'], '未知'),
            '置信度': f"{round(result['confidence'] * 100, 2)}%",
            '正面关键词': ','.join(result['positive_words']) if result['positive_words'] else '',
            '负面关键词': ','.join(result['negative_words']) if result['negative_words'] else ''
        })
    
    df = pd.DataFrame(data)
    
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        df.to_excel(writer, index=False, sheet_name='分析结果')
        
        worksheet = writer.sheets['分析结果']
        for column in worksheet.columns:
            max_length = 0
            column = [cell for cell in column]
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(cell.value)
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            worksheet.column_dimensions[column[0].column_letter].width = adjusted_width
    
    return output_path
