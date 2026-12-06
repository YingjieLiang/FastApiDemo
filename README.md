# FastApiDemo

一个结构清晰、可直接运行的 **FastAPI + SQLAlchemy 2.0 + Pydantic v2 + pytest** 后端练习项目，围绕「任务管理（Tasks CRUD）」演示现代 FastAPI 项目的常见分层与工程实践。

## 项目结构

```text
FastApiDemo/
├── app/
│   ├── api/
│   │   ├── deps.py                 # 公共依赖注入（如 DBSession）
│   │   └── v1/
│   │       ├── endpoints/
│   │       │   ├── health.py       # 健康检查接口
│   │       │   └── tasks.py        # 任务 CRUD 接口
│   │       └── router.py           # v1 版本路由汇总
│   ├── core/
│   │   ├── config.py               # Pydantic Settings 配置管理
│   │   └── exceptions.py           # 自定义业务异常与全局异常处理
│   ├── db/
│   │   └── session.py              # SQLAlchemy 引擎、Session 与建表初始化
│   ├── models/
│   │   └── task.py                 # SQLAlchemy 2.0 ORM 模型
│   ├── schemas/
│   │   └── task.py                 # Pydantic 请求/响应模型与校验规则
│   ├── services/
│   │   └── task_service.py         # 业务逻辑层（与 HTTP 解耦）
│   └── main.py                     # FastAPI 应用工厂、中间件与 lifespan
├── tests/
│   ├── conftest.py                 # 测试数据库隔离与 TestClient 夹具
│   ├── test_health.py              # 健康检查与中间件响应头测试
│   └── test_tasks.py               # 任务 CRUD 与边界校验测试
├── .env.example                    # 环境变量示例
├── .gitignore
└── pyproject.toml
```

## 环境准备与运行

项目推荐使用 `uv` 管理虚拟环境和依赖，同时也支持标准 `pip`：

### 方式一：使用 `uv`（推荐）

```bash
git clone https://github.com/YingjieLiang/FastApiDemo.git
cd FastApiDemo

# 1. 安装运行依赖与开发测试依赖
uv sync --extra dev

# 2. （可选）复制环境变量文件
cp .env.example .env

# 3. 启动开发服务器（支持热重载）
uv run uvicorn app.main:app --reload
```

### 方式二：使用 `venv` + `pip`

```bash
git clone https://github.com/YingjieLiang/FastApiDemo.git
cd FastApiDemo

python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

uvicorn app.main:app --reload
```

启动后可访问：

- **Swagger UI（交互式接口文档）**：http://127.0.0.1:8000/docs
- **ReDoc 文档**：http://127.0.0.1:8000/redoc
- **根路径欢迎页**：http://127.0.0.1:8000/
- **健康检查**：http://127.0.0.1:8000/api/v1/health

## 运行测试

```bash
uv run pytest -v
```

测试使用独立的临时 SQLite 数据库，并通过 `app.dependency_overrides` 覆盖 `get_db`，不会污染本地开发数据库 `fastapi_demo.db`。

## 常用 curl 示例

```bash
# 1. 创建任务
curl -X POST "http://127.0.0.1:8000/api/v1/tasks" \
  -H "Content-Type: application/json" \
  -d '{"title": "学习 FastAPI 依赖注入", "description": "完成 CRUD 与测试练习", "priority": 2}'

# 2. 查询任务列表（支持 status、关键词 q、分页 skip/limit）
curl "http://127.0.0.1:8000/api/v1/tasks?status=todo&q=FastAPI&skip=0&limit=10"

# 3. 获取单个任务详情
curl "http://127.0.0.1:8000/api/v1/tasks/1"

# 4. 局部更新任务（PATCH）
curl -X PATCH "http://127.0.0.1:8000/api/v1/tasks/1" \
  -H "Content-Type: application/json" \
  -d '{"status": "done", "priority": 1}'

# 5. 删除任务
curl -X DELETE "http://127.0.0.1:8000/api/v1/tasks/1"
```

## 练习建议

掌握当前项目结构后，可以尝试逐步扩展以下功能来巩固 FastAPI：

1. **增加认证与鉴权**：引入用户模型（`User`）、密码哈希与 JWT（`OAuth2PasswordBearer`），让每个用户只能管理自己的任务。
2. **表关联设计**：新增 `Tag` 或 `Category` 模型，练习 SQLAlchemy 的一对多 / 多对多关系以及联表查询。
3. **数据库迁移与 PostgreSQL**：将 SQLite 替换为 PostgreSQL，并引入 `Alembic` 管理数据库 Schema 迁移，替代 `create_all`。
4. **异步改造**：将 `Session` 和路由改造为 `AsyncSession` + `aiosqlite` / `asyncpg`，体会异步数据库 I/O 与连接池管理。
