from app import create_app
import os

app = create_app()

if __name__ == '__main__':
    upload_dir = os.path.join(os.path.dirname(__file__), 'uploads')
    if not os.path.exists(upload_dir):
        os.makedirs(upload_dir)
    
    print("=" * 50)
    print("文本情感分析可视化平台 - 后端服务")
    print("=" * 50)
    print(f"服务地址: http://localhost:5000")
    print(f"API前缀: /api")
    print("=" * 50)
    print("默认管理员账户:")
    print("  用户名: admin")
    print("  密码: admin123")
    print("=" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
