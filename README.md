# Python 后端项目集

两个用 **FastAPI + MySQL** 写的后端项目，以及配套的 pytest 接口测试与部署配置。

| 项目 | 目录 | 说明 | 测试 |
|---|---|---|---|
| 记账 API | [`ledger_api/`](ledger_api/) | 9 个接口：记录的增删改查、批量导入、分类统计、汇总统计、分页与关键词筛选 | 54 passed |
| 工单系统 | [`tickets/`](tickets/) | 5 个接口：建单、分页/状态筛选、详情、状态机变更、变更审计日志 | 19 passed（18 业务 + 1 回滚实验） |

## 技术栈

Python 3.13 · FastAPI · MySQL 8.4 · pymysql · pytest · nginx · systemd · WSL / Linux

## 两个项目的关系

两个项目用的是同一套架子：FastAPI 路由 + pymysql 参数化查询 + pytest 测试库隔离
（独立测试库 + `conftest.py` 里的 `autouse` 清表 fixture） + 统一的状态码语义。
差别在业务模型：**记账是流水账**（CRUD + 聚合统计），**工单是有状态流转的单据**
（字典表状态机 + 事务化审计日志）。

## 目录结构

```
python-roadmap/
├── ledger_api/          # 项目一：记账 API（含 README、DEPLOY.md、deploy/ 配置）
├── tickets/             # 项目二：工单系统（含 README、tests/用例设计.md）
├── archive/             # 学习期练习代码（容器 / 函数 / 类 / 模块 / SQL / FastAPI 起步）
├── requirements.txt
└── README.md
```

## 快速开始

每个项目目录下各有自己的 README（含建库、配 `.env`、装依赖、起服务的完整步骤）。
通用流程：

```powershell
cd <项目目录>
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
# 浏览器打开 http://127.0.0.1:8000/docs
```

> 数据库账号密码写在各自目录的 `.env` 里（已在 `.gitignore` 中，不提交）。
> 测试用独立库（`ledger_test` / `tickets_test`），不会碰正式数据。

## 运行测试

```powershell
cd ledger_api
..\.venv\Scripts\python.exe -m pytest -q    # 54 passed

cd ..\tickets
..\.venv\Scripts\python.exe -m pytest -q    # 19 passed
```

## 关于 archive/

`archive/` 里是学习期的练习代码和提交记录，按天存放（容器、函数、类、模块、SQL、
FastAPI 起步），保留下来是为了留下真实的提交轨迹。**不用管它，看两个项目即可。**
