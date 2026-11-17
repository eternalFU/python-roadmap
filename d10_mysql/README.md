# 记账 API（ledger）

一个用 FastAPI + MySQL 实现的记账后端，支持分页筛选、分类统计、批量导入。

## 技术栈
- Python 3.13 / FastAPI 0.162 / Uvicorn
- MySQL 8.4（InnoDB，utf8mb4）+ PyMySQL
- 配置：python-dotenv（`.env`，密码不进仓库）

## 接口
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /records | 分页（limit/offset）+ 关键词过滤（q）+ 分类过滤（category_id） |
| GET | /records/{id} | 单条 |
| POST | /records | 新增，201 |
| PUT | /records/{id} | 整体替换 |
| PATCH | /records/{id} | 部分更新（exclude_unset + 列名白名单） |
| DELETE | /records/{id} | 删除，204 |
| POST | /records/bulk | 批量导入（单事务，原子性） |
| GET | /stats/by-category | 按分类统计支出（LEFT JOIN + GROUP BY） |
| GET | /stats/summary | 收支汇总 |

## 设计与取舍
- **分页**：`ORDER BY id` + `LIMIT/OFFSET`；`COUNT(*)` 与列表查询共用同一个 WHERE
- **金额**：`DECIMAL(10,2)` 存储（避免浮点误差），返回时转 float
- **更新**：PATCH 用 Pydantic 的 `exclude_unset` 只更新传入字段；列名走白名单拼接
- **批量**：`executemany` + 单事务，失败整批回滚

## 索引与验证
- `records.category_id` 建了索引
- `EXPLAIN SELECT * FROM records WHERE category_id = 1`
  - 建索引前：`type=ALL`
  - 建索引后：`type=ref, key=idx_records_category_id`
- 反例：`WHERE ABS(amount) > 10` 走不了索引（列被函数包住）

## 迁移记录
原型用 SQLite 开发；D10 迁到 MySQL，**只改连接层与占位符，业务 SQL 零改动**。

## 本地运行
（略，三条命令）