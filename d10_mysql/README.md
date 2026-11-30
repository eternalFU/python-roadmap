# 记账 API（ledger）

一个用 FastAPI + MySQL 实现的记账后端，支持分页筛选、分类统计、批量导入。

## 技术栈

- Python 3.13+（本地 3.13 / 部署 3.14）
- FastAPI 0.162 / Uvicorn
- MySQL 8.4（InnoDB，utf8mb4）+ PyMySQL
- 配置：python-dotenv（`.env`，密码不进仓库）

## 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /records | 分页（limit/offset）+ 关键词过滤（q）+ 分类过滤（category_id） |
| GET | /records/{id} | 单条 |
| POST | /records | 新增，201 |
| PUT | /records/{id} | 整体替换 |
| PATCH | /records/{id} | 部分更新（`exclude_unset` + 列名白名单） |
| DELETE | /records/{id} | 删除，204 |
| POST | /records/bulk | 批量导入（单事务，原子性） |
| GET | /stats/by-category | 按分类统计支出（LEFT JOIN + GROUP BY） |
| GET | /stats/summary | 收支汇总 |

## 设计与取舍

- **分页**：`ORDER BY id` + `LIMIT/OFFSET`；`COUNT(*)` 与列表查询共用同一个 WHERE
- **金额**：`DECIMAL(10,2)` 存储（避免浮点误差），返回时转 float
- **更新**：PATCH 用 Pydantic 的 `exclude_unset` 只更新传入字段；列名走白名单拼接
- **批量**：`executemany` + 单事务，失败整批回滚

## 部署

- 环境：Ubuntu 26.04 + Python 3.14 + MySQL 8.4 + nginx
- 进程管理：systemd（`User=eternal`、`Restart=always`，崩溃自动重启已验证）
- 反向代理：nginx 监听 80，转发到 `127.0.0.1:8000`（应用端口不对外暴露）
- 公网访问：Cloudflare Tunnel（免费 HTTPS，地址随隧道变化）
- 配置文件随仓库管理：`deploy/ledger.service`、`deploy/ledger.nginx`
- 详细步骤：见 [DEPLOY.md](DEPLOY.md)

## 索引与验证

- `records.category_id` 建了索引
- `EXPLAIN SELECT * FROM records WHERE category_id = 1`
  - 建索引前：`type=ALL`
  - 建索引后：`type=ref`，`key=idx_records_category_id`
- 反例：`WHERE ABS(amount) > 10` 走不了索引（列被函数包住）

## 迁移记录

原型用 SQLite 开发；迁到 MySQL 时**只改连接层与占位符，业务 SQL 零改动**。

## 本地运行

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

打开 <http://127.0.0.1:8000/docs>。

## 测试

本项目包含 **39 条**自动化接口测试用例（pytest + TestClient）。

覆盖范围：CRUD、参数边界值（边界/越界）、错误码（404/400/422/500）、PATCH 与 PUT 的语义差异、批量插入的原子性回滚、SQL 注入防御。

测试隔离：独立 `ledger_test` 库，每条用例前清表；用例设计见 [tests/用例设计.md](tests/用例设计.md)。

```bash
# 运行全部测试
python -m pytest -v

# 生成可视化报告（单文件，可直接发人）
python -m pytest --html=report.html --self-contained-html
```

## 排错经验

- `200/CHDIR` 启动失败 → `WorkingDirectory` 路径错（少写一个 `s` 也报，真实踩过）
- `203/EXEC` 启动失败 → `ExecStart` 必须是绝对路径
- systemd 的 `EnvironmentFile` **不解析引号** → 密码带引号会连不上库
- 502 → 先用 `curl` 直连 8000，判断是 nginx 还是应用的问题
