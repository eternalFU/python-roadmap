![Swagger UI](docs/demo.jpg)
# 工单系统（Ticket System）
记录任务的创建与流转，跟踪每条工单从“待处理”到“已完成”的过程。含状态机校验与变更审计日志。

## 功能
- 建单 / 列表（分页+状态筛选）/ 详情
- 状态流转：0 待处理 → 1 处理中 → 2 已完成（终态不可回退）
- 状态变更审计日志

## 技术栈
Python 3.13 / FastAPI / MySQL 8.4 / pymysql / pytest

## 快速开始

前置：Python 3.11+、MySQL 8.0+

1. 建库建账号（MySQL 里执行）
```sql
CREATE DATABASE tickets CHARACTER SET utf8mb4;
CREATE DATABASE tickets_test CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'tickets'@'localhost' IDENTIFIED BY '改成你的密码';
GRANT ALL PRIVILEGES ON tickets.*      TO 'tickets'@'localhost';
GRANT ALL PRIVILEGES ON tickets_test.* TO 'tickets'@'localhost';
```

2. 装依赖
```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. 配 `.env`（`DB_USER` / `DB_PASSWORD` 填上一步那个）
```ini
DB_HOST=127.0.0.1
DB_PORT=3306
DB_USER=tickets
DB_PASSWORD=改成你的密码
DB_NAME=tickets
```

4. 起服务
```bash
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

5. 打开 http://127.0.0.1:8000/docs ，点 `POST /tickets` 建一条，再 `PATCH` 改状态

## 接口
本服务操作单表 `tickets`，共提供 5 个核心接口：

| 方法    | 路径                            | 功能说明                |
|-------|-------------------------------|---------------------|
| POST  | `/tickets`                    | 创建工单                |
| GET   | `/tickets`                    | 查询工单列表（支持分页与状态筛选）   |
| GET   | `/tickets/{ticket_id}`        | 查询单条工单详情            |
| PATCH | `/tickets/{ticket_id}/status` | 变更工单状态（带状态机校验与审计日志） |
| GET   | `/tickets/{ticket_id}/logs`   | 查看工单修改日志            |

## 设计说明

**状态机用字典，不用 if 链。**
迁移规则写在 `ALLOWED = {0: {1}, 1: {0, 2}, 2: set()}` 里，判断逻辑只有一行 `new in ALLOWED.get(old, set())`。
加一个新状态只改这张表，不动任何判断代码。

**改状态与写日志在同一个事务里。**
`change_status` 先 SELECT 取旧状态判 404，校验迁移合法后 UPDATE + INSERT 日志，最后统一 commit；
异常时 rollback 并重新抛出。这样不会出现"状态改了、日志没写"的断链状态。

**404 / 409 / 422 的分工。**
资源不存在 → 404；参数不合法（status=99，被 Pydantic 的 Literal 拦）→ 422；
资源存在、参数合法但当前状态不允许 → 409。

## 测试
共 **19 条**：18 条业务接口用例 + 1 条事务回滚实验。
用例设计（等价类 / 边界值 / 逐条对应）见 [tests/用例设计.md](tests/用例设计.md)

运行指令
```powershell
python -m pytest -q
```

## 部署
本机 WSL（Ubuntu）内以 uvicorn 跑在 8001，通过 SSH 反向隧道（pinggy）临时暴露到公网
（免费隧道会过期，地址不固定）。项目一占用 8000，两个服务并行运行。

## 项目结构
tickets/
├── tests/
│   ├── test_tickets.py          # 业务接口测试用例（CRUD、状态机、日志等）
│   ├── test_transaction_lab.py  # 事务回滚对照实验用例
│   └── 用例设计.md               # 测试用例设计文档
├── .env                         # 环境变量（数据库配置，不提交到 Git）
├── conftest.py                  # pytest 全局夹具（TestClient、数据清理等）
├── db.py                        # 数据库连接与建表初始化逻辑
├── main.py                      # FastAPI 入口与路由接口定义
├── models.py                    # Pydantic 请求/响应模型
├── README.md                    # 项目说明文档
└── requirements.txt             # Python 依赖清单

## 我做这个项目踩到的坑

1. **测试辅助函数返回值是列表**：`seed()` 建 2 条返回 `[id1, id2]`，我当单个 id 用，
   URL 拼成 `/tickets/[1, 2]` → 422 → `KeyError: 'status'`。看着像接口不返回字段，
   其实是测试自己拼错。修法：统一返回值形状。
2. **非法迁移用例的假绿**：测 `2→1` 时偷懒直接 `PATCH {"status": 2}`，从 0 到 2 本身就被
   状态机拦了，`assert 409` 通过但理由是错的。修法：先沿合法路径 `0→1→2` 把起点造出来。
3. **`created_At` 大小写**：建表写成 `created_At`，MySQL 列名不敏感所以测试全绿，
   但 JSON 输出的 key 跟着变大写。改成 `created_at`（`ALTER ... CHANGE`）。

## 两个项目的关系

本仓库有两个项目：`ledger_api/` 是记账 API（9 个接口，CRUD + 统计 + 分页），
`tickets/` 是工单系统（5 个接口，状态机 + 审计日志）。
两者复用同一套架子（FastAPI + pymysql + pytest 隔离 + conftest），差别在业务模型：
一个是流水账，一个是有状态流转的工单。