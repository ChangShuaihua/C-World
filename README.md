# C_World

C_World 是一个融合 AI 对话、会话管理和私有知识库问答的 Agent 平台。

当前后端基于 FastAPI、SQLAlchemy、MySQL、Redis、LangChain 和 ChromaDB；前端基于 Vue 3、TypeScript、Vite 和 Pinia。

## 功能

- 用户注册、登录和 JWT 鉴权
- 多会话管理、重命名和删除
- 普通 AI 对话和 SSE 流式输出
- PDF、DOCX、Markdown、TXT 文档上传
- 文档解析、切片、Embedding 和向量检索
- 基于用户隔离的知识库问答
- MySQL 数据持久化
- 数据库外键和级联删除

## 项目结构

```text
C-World/
├── backend/              # FastAPI 后端
│   ├── app/api/          # API 路由
│   ├── app/services/     # 对话、LLM、知识库和 RAG 服务
│   ├── app/models/       # SQLAlchemy 数据模型
│   ├── app/tests/        # pytest 自动化测试
│   └── alembic/          # 数据库迁移
├── frontend/             # Vue 3 前端
├── docker-compose.yml    # 全栈和基础设施编排
└── README.md
```

## 快速启动：Docker

在项目根目录执行：

```powershell
docker compose up -d --build
```

服务地址：

| 服务 | 地址 |
| --- | --- |
| 前端 | http://localhost:5173 |
| 后端 API | http://localhost:8000 |
| Swagger 文档 | http://localhost:8000/docs |
| MySQL | localhost:3307 |
| Redis | localhost:6379 |

查看日志：

```powershell
docker compose logs -f backend
```

停止服务：

```powershell
docker compose down
```

## 本地启动后端

先启动 MySQL 和 Redis：

```powershell
cd D:\BandF\AI\C-World
docker compose up -d mysql redis
```

使用项目已有的 Python 虚拟环境：

```powershell
cd D:\BandF\AI\C-World\backend
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m alembic upgrade head
python -m uvicorn app.main:app --reload
```

如果 PowerShell 不允许激活虚拟环境，可以直接执行：

```powershell
cd D:\BandF\AI\C-World\backend
.\.venv\Scripts\python.exe -m alembic upgrade head
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

后端 API 默认地址为 `http://localhost:8000`，接口文档为 `http://localhost:8000/docs`。

## 本地启动前端

```powershell
cd D:\BandF\AI\C-World\frontend
npm install
npm run dev
```

前端开发地址为 `http://localhost:5173`。

常用命令：

```powershell
npm run type-check
npm run build
npm run preview
```

## 环境变量

后端配置文件为 `backend/.env`，可以参考 `backend/.env.example`。

常用配置：

```dotenv
DATABASE_URL=mysql+pymysql://cworld:cworld_pass@localhost:3307/cworld?charset=utf8mb4
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=请替换为生产环境密钥
LLM_MODEL=deepseek-chat
LLM_BASE_URL=https://api.deepseek.com
LLM_API_KEY=你的模型 API Key
EMBEDDING_PROVIDER=local
EMBEDDING_MODEL=BAAI/bge-small-zh-v1.5
```

如果使用 OpenAI 兼容的 Embedding 服务，可以设置：

```dotenv
EMBEDDING_PROVIDER=openai
EMBEDDING_BASE_URL=https://api.openai.com/v1
EMBEDDING_API_KEY=你的 Embedding API Key
```

首次使用本地 Embedding 时，`sentence-transformers` 可能会下载模型文件。

## 数据存储与用户隔离

用户、会话和消息存储在 MySQL 中：

```text
user
└── conversation
    └── message
```

知识库文件和文档切片也按 `user_id` 绑定。Chroma 向量库按用户使用独立 Collection，例如：

```text
user_1
user_2
```

数据库外键关系包括：

- `conversation.user_id -> user.id`
- `message.conversation_id -> conversation.id`
- `knowledge_file.user_id -> user.id`
- `document_chunk.file_id -> knowledge_file.id`

这些关系使用 `ON DELETE CASCADE`。应用层仍会校验 JWT 对应的 `user_id`，数据库约束用于防止孤立数据和越权关联。

更新数据库结构：

```powershell
cd D:\BandF\AI\C-World\backend
.\.venv\Scripts\python.exe -m alembic upgrade head
```

## 自动化测试

安装依赖：

```powershell
cd D:\BandF\AI\C-World\backend
.\.venv\Scripts\pip.exe install -r requirements.txt
```

运行全部测试：

```powershell
.\.venv\Scripts\python.exe -m pytest app\tests -q
```

只运行 Agent/RAG 测试：

```powershell
.\.venv\Scripts\python.exe -m pytest app\tests\test_agent.py -q
```

只运行认证测试：

```powershell
.\.venv\Scripts\python.exe -m pytest app\tests\test_auth.py -q
```

## Agent 与 RAG 流程

```text
用户问题
  -> JWT 鉴权
  -> 读取当前会话历史
  -> 可选：检索当前用户知识库
  -> 拼接 System Prompt 和上下文
  -> 调用 DeepSeek/OpenAI 兼容模型
  -> SSE 流式返回
  -> 保存用户消息和 AI 消息
```

当前知识库处理流程为：

```text
上传文件 -> 文档解析 -> 文本切片 -> Embedding -> Chroma 向量库 -> 相似度检索
```

## 常见问题

### 后端无法连接 MySQL

确认 MySQL 容器已启动，并使用本项目默认端口 `3307`：

```powershell
docker compose ps
docker compose logs mysql
```

### `pytest` 找不到

使用项目虚拟环境安装：

```powershell
.\.venv\Scripts\python.exe -m pip install pytest
```

### 前端 TypeScript 提示 `baseUrl` 弃用

当前项目使用 `@/*` 路径别名，TypeScript 5.x 仍需要 `baseUrl` 配合 `paths`。同时项目已开启 `forceConsistentCasingInFileNames`，用于提前发现文件名大小写问题。

### 模型调用失败

检查 `backend/.env` 中的 `LLM_API_KEY`、`LLM_BASE_URL` 和 `LLM_MODEL` 是否正确，并确认模型服务可访问。

