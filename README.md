# 文本情感分析可视化平台

一个基于Vue3 + Flask + SnowNLP + ECharts的文本情感分析可视化平台，支持单文本分析和批量文件分析，提供丰富的数据可视化展示。

## 功能模块

### 1. 用户登录与权限管理模块
- 用户注册、登录、退出
- 个人信息管理
- 普通用户和管理员权限控制
- JWT Token身份认证

### 2. 单文本情感分析模块
- 文本输入框和提交按钮
- 实时显示分析结果（积极/消极/中性）
- 置信度百分比展示
- 情感分值仪表盘
- 正面/负面关键词提取

### 3. 批量文本情感分析模块
- 支持上传TXT、CSV、Excel文件
- 自动逐行分析文本
- 展示整体情感分布统计
- 下载Excel分析结果报表

### 4. 数据可视化展示模块
- 情感占比饼图
- 情感趋势折线图（近7天/30天/90天）
- 正面词和负面词词云图
- 情感分布柱状图
- 管理员专用全局数据统计大屏

### 5. 历史记录与数据管理模块
- 个人历史分析记录列表
- 支持搜索、筛选、分页
- 查看详情、删除记录
- 清空所有记录
- 管理员可查看所有用户的分析记录

### 6. 系统管理模块（管理员专用）
- 用户管理（查看、禁用/启用、切换角色、重置密码）
- 系统日志查看
- 全局数据统计
- 数据清理功能

## 技术栈

### 前端
- **Vue 3** - 渐进式JavaScript框架
- **Element Plus** - Vue 3 UI组件库
- **ECharts** - 数据可视化图表库
- **echarts-wordcloud** - 词云图插件
- **Pinia** - 状态管理
- **Vue Router** - 路由管理
- **Axios** - HTTP请求库
- **Vite** - 构建工具

### 后端
- **Python 3.8+**
- **Flask** - Web框架
- **Flask-SQLAlchemy** - ORM框架
- **Flask-JWT-Extended** - JWT认证
- **Flask-CORS** - 跨域处理
- **SnowNLP** - 中文情感分析库
- **Pandas** - 数据处理
- **openpyxl** - Excel文件处理
- **PyMySQL** - MySQL驱动

### 数据库
- **MySQL 8.0+**

## 项目结构

```
li2/
├── backend/                    # 后端Flask项目
│   ├── app/
│   │   ├── __init__.py        # Flask应用初始化
│   │   ├── models/             # 数据库模型
│   │   │   └── __init__.py    # User, AnalysisRecord, BatchAnalysis, SystemLog
│   │   ├── routes/             # 路由模块
│   │   │   ├── __init__.py
│   │   │   ├── auth.py         # 认证路由
│   │   │   ├── analysis.py     # 分析路由
│   │   │   ├── history.py      # 历史记录路由
│   │   │   └── admin.py        # 管理员路由
│   │   └── utils/              # 工具模块
│   │       ├── __init__.py
│   │       ├── sentiment.py    # 情感分析工具
│   │       └── file_handler.py # 文件处理工具
│   ├── requirements.txt        # Python依赖
│   └── run.py                  # 启动文件
├── frontend/                   # 前端Vue3项目
│   ├── src/
│   │   ├── api/                # API接口
│   │   ├── layouts/            # 布局组件
│   │   ├── router/             # 路由配置
│   │   ├── store/              # 状态管理
│   │   ├── utils/              # 工具函数
│   │   ├── views/              # 页面组件
│   │   │   ├── admin/          # 管理员页面
│   │   │   ├── Login.vue
│   │   │   ├── Register.vue
│   │   │   ├── Dashboard.vue
│   │   │   ├── SingleAnalysis.vue
│   │   │   ├── BatchAnalysis.vue
│   │   │   ├── History.vue
│   │   │   ├── Visualization.vue
│   │   │   └── Profile.vue
│   │   ├── App.vue
│   │   └── main.js
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── database/
│   └── init.sql                # 数据库初始化脚本
└── README.md
```

## 安装与运行

### 环境准备

确保已安装以下软件：
- Python 3.8+
- Node.js 16+
- MySQL 8.0+

### 步骤1：配置数据库

1. 创建MySQL数据库：
```sql
CREATE DATABASE sentiment_analysis DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. 修改后端配置（如需）：
   编辑 `backend/app/__init__.py` 文件，修改数据库连接配置：
```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://用户名:密码@localhost/sentiment_analysis'
```

### 步骤2：安装后端依赖

```bash
cd backend
pip install -r requirements.txt
```

### 步骤3：安装前端依赖

```bash
cd frontend
npm install
```

### 步骤4：启动后端服务

```bash
cd backend
python run.py
```

后端服务将在 http://localhost:5000 启动

### 步骤5：启动前端开发服务器

```bash
cd frontend
npm run dev
```

前端服务将在 http://localhost:3000 启动

### 步骤6：访问系统

打开浏览器访问 http://localhost:3000

### 默认账户

- **管理员账户**：
  - 用户名：`admin`
  - 密码：`admin123`

## API接口说明

### 认证接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/auth/register | 用户注册 |
| POST | /api/auth/login | 用户登录 |
| POST | /api/auth/logout | 用户登出 |
| GET | /api/auth/profile | 获取用户信息 |
| PUT | /api/auth/profile | 更新用户信息 |

### 分析接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/analysis/single | 单文本分析 |
| POST | /api/analysis/batch/upload | 批量文件上传分析 |
| GET | /api/analysis/batch/<batch_id> | 获取批量分析结果 |
| GET | /api/analysis/batch/<batch_id>/download | 下载分析结果 |
| GET | /api/analysis/statistics | 获取统计数据 |

### 历史记录接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/history/records | 获取分析记录列表 |
| GET | /api/history/records/<id> | 获取记录详情 |
| DELETE | /api/history/records/<id> | 删除记录 |
| DELETE | /api/history/records | 清空所有记录 |
| GET | /api/history/trend | 获取情感趋势 |
| GET | /api/history/word-frequency | 获取词频统计 |

### 管理员接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/admin/dashboard | 获取仪表盘数据 |
| GET | /api/admin/users | 获取用户列表 |
| GET | /api/admin/users/<id> | 获取用户详情 |
| POST | /api/admin/users/<id>/toggle-status | 切换用户状态 |
| POST | /api/admin/users/<id>/change-role | 修改用户角色 |
| POST | /api/admin/users/<id>/reset-password | 重置用户密码 |
| GET | /api/admin/analyses | 获取所有分析记录 |
| GET | /api/admin/logs | 获取系统日志 |
| GET | /api/admin/statistics/trend | 获取全局趋势 |
| POST | /api/admin/clean-data | 清理数据 |

## 功能使用说明

### 单文本分析

1. 登录系统后，点击左侧菜单"单文本分析"
2. 在文本输入框中输入要分析的文本（最多5000字）
3. 点击"开始分析"按钮
4. 系统将显示：
   - 情感倾向（积极/消极/中性）
   - 置信度百分比
   - 情感分值仪表盘
   - 正面/负面关键词

### 批量文件分析

1. 点击左侧菜单"批量分析"
2. 上传支持的文件格式：
   - TXT文件：每行一个文本
   - CSV文件：自动识别文本列
   - Excel文件（.xlsx/.xls）：自动识别文本列
3. 点击"开始分析"按钮
4. 分析完成后将显示：
   - 统计摘要（总条数、各情感数量）
   - 情感分布饼图和柱状图
   - 详细结果列表
   - 可下载Excel报表

### 数据可视化

1. 点击左侧菜单"数据可视化"
2. 可查看：
   - 情感趋势图（支持选择7天/30天/90天）
   - 情感占比饼图
   - 正面关键词词云
   - 负面关键词词云
   - 情感分布柱状图

### 管理员功能

1. 使用管理员账户登录
2. 点击顶部"管理员后台"进入后台管理
3. 功能包括：
   - **仪表盘**：全局数据概览
   - **用户管理**：查看所有用户、禁用/启用、切换角色、重置密码
   - **分析记录**：查看所有用户的分析记录
   - **全局统计**：全局数据可视化
   - **系统日志**：查看系统操作日志
   - **系统设置**：数据清理、系统信息

## 注意事项

1. **首次运行**：Flask应用会自动创建数据库表和默认管理员账户
2. **文件大小限制**：单个文件最大16MB
3. **中文支持**：SnowNLP主要针对中文文本，英文文本效果可能不佳
4. **安全建议**：生产环境请修改默认密码和JWT密钥

## 常见问题

### Q: 无法连接MySQL数据库？

A: 请检查：
1. MySQL服务是否启动
2. 数据库用户名密码是否正确
3. 数据库是否已创建
4. 防火墙是否开放3306端口

### Q: 前端无法访问后端API？

A: 请检查：
1. 后端服务是否正常运行在5000端口
2. 前端代理配置是否正确（vite.config.js）
3. 浏览器控制台是否有CORS错误

### Q: SnowNLP安装失败？

A: 尝试使用国内镜像源：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 许可证

MIT License
