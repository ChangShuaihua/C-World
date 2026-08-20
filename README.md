# C World

融合人工智能与知识管理能力的 AI Agent 平台。

> C = Connect(连接)· Cognition(认知)· Create(创造)

## 技术栈

- **前端**:Vue3 + TypeScript + Vite + Pinia + Vue Router + TailwindCSS v4 + Axios + SSE
- **后端**:FastAPI + SQLAlchemy + MySQL + Redis + LangChain + ChromaDB
- **LLM**:默认 DeepSeek(OpenAI 兼容协议,可配置)

## 目录结构

```
C-World/
├── MD/             # 设计文档(PRD/架构/数据库/API/UI/RAG)
├── backend/        # FastAPI 后端
├── frontend/       # Vue3 前端
└── docker-compose.yml
```

## 快速启动

### 1. 启动 MySQL + Redis

```bash
docker compose up -d
```

> MySQL 映射到宿主机 **3307**(本机 3306 常被原生 mysqld 占用),Redis 用 6379。

### 2. 启动后端

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt          # 国内可加: -i https://pypi.tuna.tsinghua.edu.cn/simple
cp .env.example .env          # 填入 DEEPSEEK_API_KEY
alembic upgrade head          # 首次运行创建表结构
uvicorn app.main:app --reload
```

- 接口文档:http://localhost:8000/docs
- 表结构由 Alembic 管理,改动模型后用 `alembic revision --autogenerate` 生成迁移。

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

### 4. 走查主流程

注册 → 登录 → 新建会话 → 流式问答 → 知识库上传文件 → 开启「知识库问答」提问。

## 环境变量

后端 `.env`:

| 变量 | 说明 | 默认值 |
|---|---|---|
| `DATABASE_URL` | MySQL 连接串 | `mysql+pymysql://cworld:cworld_pass@localhost:3307/cworld?charset=utf8mb4` |
| `REDIS_URL` | Redis 连接串 | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT 密钥(生产必改,≥32 字符) | `cworld-dev-secret-key-change-in-production-0123456789` |
| `LLM_MODEL` / `LLM_BASE_URL` / `LLM_API_KEY` | DeepSeek 模型与密钥 | `deepseek-chat` / `https://api.deepseek.com` |
| `EMBEDDING_PROVIDER` | `local`(本地 bge)或 `openai`(OpenAI 兼容) | `local` |
| `EMBEDDING_MODEL` | 本地 embedding 模型 | `BAAI/bge-small-zh-v1.5` |

## 说明

- **本地 embedding** 依赖 `sentence-transformers`(会拉取 torch,首次下载模型约数百 MB)。如需轻量,将 `EMBEDDING_PROVIDER=openai` 并配置 `EMBEDDING_BASE_URL`/`EMBEDDING_API_KEY` 指向任意 OpenAI 兼容 embedding 服务。
- `GET /chat/stream` 经 query 传 `message`,超长文本受 URL 长度限制(V1 约定)。
- Redis 在 V1 已 provision,用于登录限流/缓存的最小用途,后续版本扩展会话缓存等。
- 上传解析为异步后台任务,文件列表的「解析状态」通过轮询 `/knowledge/list` 刷新。
