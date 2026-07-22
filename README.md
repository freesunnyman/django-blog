# Django Blog 博客系统

一个功能丰富的 Django 6.0 博客系统，集成了文档管理、AI 聊天、脚本编辑器和万年历功能。

## 🌟 主要功能

### 1. 博客系统
- **文章管理**: 支持 Markdown 和 PDF 文件上传与解析
- **分类管理**: 文章分类与分类详情页
- **搜索功能**: 文章搜索和筛选
- **响应式设计**: 现代化前端界面

### 2. AI 聊天功能
- **多模型支持**: 集成 8 种主流大语言模型
  - 通义千问 (Qwen)
  - 豆包 (Doubao)  
  - DeepSeek
  - 智谱清言 (Zhipu AI)
  - Kimi (月之暗面)
  - 零一万物 (Lingyiwanwu)
  - 百川智能 (Baichuan)
  - 讯飞星火 (Spark)
- **会话管理**: 聊天会话历史和管理
- **流式响应**: 实时聊天体验

### 3. 脚本编辑器
- **在线编辑**: 内置 Python 脚本编辑器
- **代码管理**: 脚本创建、编辑、删除
- **实时运行**: 脚本执行和输出

### 4. 万年历
- **农历/公历转换**: 日期相互转换
- **宜忌查询**: 每日宜忌信息
- **节日信息**: 中国传统节日和公历节日
- **iCal 导出**: 日历文件下载

### 5. 下载管理
- **后台下载**: 异步下载任务
- **进度跟踪**: 实时下载进度
- **错误处理**: 下载失败重试

## 🚀 快速开始

### 环境要求
- Python 3.11+
- Django 6.0.4+

### 安装步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd django-blog
   ```

2. **创建虚拟环境**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # macOS/Linux
   # 或
   .venv\Scripts\activate  # Windows
   ```

3. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

4. **配置环境变量**
   ```bash
   cp .env.example .env
   # 编辑 .env 文件，配置 API Key
   ```

5. **数据库迁移**
   ```bash
   python manage.py migrate
   ```

6. **创建超级用户**
   ```bash
   python manage.py createsuperuser
   ```

7. **启动开发服务器**
   ```bash
   python manage.py runserver
   ```

8. **访问应用**
   - 博客首页: http://localhost:8000
   - 后台管理: http://localhost:8000/admin
   - 聊天功能: http://localhost:8000/chat
   - 脚本编辑器: http://localhost:8000/scripts
   - 万年历: http://localhost:8000/calendar

## 📋 项目结构

```
django-blog/
├── config/                 # Django 配置目录
│   ├── settings.py         # 项目配置
│   ├── urls.py             # 路由配置
│   └── wsgi.py             # WSGI 入口
├── blog/                   # 主应用目录
│   ├── models.py           # 数据模型
│   ├── views.py            # 视图函数
│   ├── urls.py             # 应用路由
│   ├── admin.py            # 后台管理
│   ├── templates/blog/     # 模板文件
│   ├── llm_config.py       # LLM 配置
│   ├── calendar_service.py # 日历服务
│   ├── download_service.py # 下载服务
│   └── utils/              # 工具函数
├── media/                  # 媒体文件存储
├── staticfiles/            # 静态文件
├── templates/              # 全局模板
├── .env                    # 环境变量
├── manage.py               # 管理脚本
└── requirements.txt        # 依赖库
```

## 🔧 配置说明

### .env 文件配置

```env
# 数据库配置 (默认 SQLite)
DATABASE_URL=sqlite:///db.sqlite3

# 语言和时区
LANGUAGE_CODE=zh-hans
TIME_ZONE=Asia/Shanghai

# LLM API 配置
QWEN_API_KEY=your_qwen_api_key
DOUBAO_API_KEY=your_doubao_api_key
DEEPSEEK_API_KEY=your_deepseek_api_key
ZHIPU_API_KEY=your_zhipu_api_key
KIMI_API_KEY=your_kimi_api_key
LINGYIWANWU_API_KEY=your_lingyiwanwu_api_key
BAICHUAN_API_KEY=your_baichuan_api_key
SPARK_API_KEY=your_spark_api_key

# 可选配置
SYSTEM_PROMPT=你的系统提示词
```

### 数据库配置

默认使用 SQLite 数据库，如需使用其他数据库，请修改 `DATABASES` 配置。

## 🎯 使用说明

### 1. 发布文章

1. 登录后台管理 (http://localhost:8000/admin)
2. 点击 "Posts" -> "Add Post"
3. 填写文章信息
4. 上传 Markdown 或 PDF 文件
5. 保存并发布

### 2. 使用聊天功能

1. 访问 http://localhost:8000/chat
2. 选择聊天模型
3. 开始聊天

### 3. 编写脚本

1. 访问 http://localhost:8000/scripts
2. 点击 "New Script"
3. 编写 Python 代码
4. 保存并运行

### 4. 使用日历

1. 访问 http://localhost:8000/calendar
2. 查询日期信息
3. 下载 iCal 文件

## 📝 开发说明

### 项目依赖

主要依赖库:
- Django 6.0.4 - 核心框架
- Markdown 3.10.2 - Markdown 解析
- pypdf 6.9.2 - PDF 文件解析
- langchain - LLM 应用框架
- langchain-community - LangChain 社区扩展
- langchain-openai - OpenAI 兼容接口
- openai - OpenAI API
- lunardate - 农历计算
- icalendar - iCal 文件生成

### 扩展开发

1. **添加新模型**
   在 `blog/llm_config.py` 中添加模型配置

2. **创建新视图**
   在 `blog/views.py` 中添加视图函数

3. **添加路由**
   在 `blog/urls.py` 中添加 URL 配置

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 邮箱: [your-email@example.com]
- GitHub: [your-github]

## 🌟 特色功能

1. **现代化架构**: 基于 Django 6.0.4 最新稳定版
2. **多模型集成**: 统一的 OpenAI 兼容接口
3. **响应式设计**: 支持多种设备访问
4. **异步处理**: 后台任务和流式响应
5. **媒体管理**: 完善的文件上传和存储方案
6. **安全配置**: 内置安全措施