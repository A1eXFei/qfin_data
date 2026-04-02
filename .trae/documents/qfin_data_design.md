# 金融数据管理系统设计文档

## 1. 项目概述

本项目是一个基于 baostock 库的金融数据管理系统，用于存储和管理从 baostock 获取的金融数据并存储到 PostgreSQL 数据库中。系统支持定时任务功能，能够自动从 baostock 获取数据并存储到数据库中。

### 1.1 主要功能

1. **证券基本资料的获取和更新**：每周日晚10点定时运行，从 baostock 获取证券的基本资料，并和数据库中的数据进行对比。新增的进行插入，已有的数据如有变化则进行更新。

2. **A股K线数据的获取和更新**：
   - 日线数据：每天晚上7点定时运行
   - 周线数据：每周六晚上7点定时运行
   - 月线数据：每月第1天晚上7点定时运行
   - 5分钟K线数据：每天晚上8点定时运行（默认禁用）
   - 15分钟K线数据：每天晚上9点定时运行（默认禁用）
   - 30分钟K线数据：每天晚上10点定时运行（默认禁用）
   - 60分钟K线数据：每天晚上11点定时运行（默认禁用）

3. **数据导出功能**：根据证券代码、开始日期、结束日期、K线类型和复权类型导出数据到 CSV 文件。

## 2. 系统架构

### 2.1 技术栈

- **Python 3.12+**：主要开发语言
- **baostock**：金融数据获取库
- **pandas**：数据处理库
- **SQLAlchemy**：数据库 ORM
- **APScheduler**：定时任务管理
- **python-dotenv**：环境变量管理
- **PostgreSQL**：数据库

### 2.2 项目结构

```
qfin_data/
├── src/
│   ├── __init__.py
│   ├── config.py          # 配置文件
│   ├── database.py        # 数据库连接和初始化
│   ├── models.py          # 数据库模型定义
│   ├── baostock_api.py    # baostock API 调用
│   ├── tasks.py           # 定时任务定义
│   └── utils.py           # 工具函数
├── main.py                # 主程序
├── pyproject.toml         # 项目依赖
├── .env                   # 环境变量配置
├── logs/                  # 日志文件目录
└── exports/               # 导出文件目录
```

## 3. 数据库设计

### 3.1 表结构

#### 3.1.1 证券基本资料表 (`stock_basic`)

| 字段名 | 数据类型 | 约束 | 描述 |
|-------|---------|------|------|
| `code` | `String(10)` | `PRIMARY KEY` | 证券代码 |
| `code_name` | `String(50)` | `NOT NULL` | 证券名称 |
| `ipo_date` | `Date` | | 上市日期 |
| `out_date` | `Date` | | 退市日期 |
| `type` | `Integer` | `NOT NULL` | 证券类型（1：股票，2：指数，3：其它，4：可转债，5：ETF） |
| `status` | `Integer` | `NOT NULL` | 上市状态（1：上市，0：退市） |
| `updated_at` | `DateTime(timezone=True)` | `DEFAULT CURRENT_TIMESTAMP` | 更新时间 |

#### 3.1.2 K线数据表

系统为不同类型的 K 线数据和不同的复权类型创建了单独的表，以提高数据库性能。

**日线数据**：
- `stock_k_data_daily_raw`：不复权
- `stock_k_data_daily_forward`：前复权
- `stock_k_data_daily_backward`：后复权

**周线数据**：
- `stock_k_data_weekly_raw`：不复权
- `stock_k_data_weekly_forward`：前复权
- `stock_k_data_weekly_backward`：后复权

**月线数据**：
- `stock_k_data_monthly_raw`：不复权
- `stock_k_data_monthly_forward`：前复权
- `stock_k_data_monthly_backward`：后复权

**5分钟K线数据**：
- `stock_k_data_5min_raw`：不复权
- `stock_k_data_5min_forward`：前复权
- `stock_k_data_5min_backward`：后复权

**15分钟K线数据**：
- `stock_k_data_15min_raw`：不复权
- `stock_k_data_15min_forward`：前复权
- `stock_k_data_15min_backward`：后复权

**30分钟K线数据**：
- `stock_k_data_30min_raw`：不复权
- `stock_k_data_30min_forward`：前复权
- `stock_k_data_30min_backward`：后复权

**60分钟K线数据**：
- `stock_k_data_60min_raw`：不复权
- `stock_k_data_60min_forward`：前复权
- `stock_k_data_60min_backward`：后复权

#### 3.1.3 K线数据表结构

| 字段名 | 数据类型 | 约束 | 描述 |
|-------|---------|------|------|
| `id` | `Integer` | `PRIMARY KEY, AUTOINCREMENT` | 主键 |
| `date` | `Date` | `NOT NULL` | 交易所行情日期 |
| `code` | `String(10)` | `NOT NULL` | 证券代码 |
| `open` | `Numeric(10, 4)` | `NOT NULL` | 开盘价 |
| `high` | `Numeric(10, 4)` | `NOT NULL` | 最高价 |
| `low` | `Numeric(10, 4)` | `NOT NULL` | 最低价 |
| `close` | `Numeric(10, 4)` | `NOT NULL` | 收盘价 |
| `preclose` | `Numeric(10, 4)` | | 前收盘价 |
| `volume` | `BigInteger` | `NOT NULL` | 成交量（股） |
| `amount` | `Numeric(20, 4)` | `NOT NULL` | 成交额（元） |
| `turn` | `Numeric(10, 6)` | | 换手率 |
| `tradestatus` | `Integer` | `NOT NULL` | 交易状态（1：正常交易，0：停牌） |
| `pct_chg` | `Numeric(10, 6)` | | 涨跌幅（百分比） |
| `is_st` | `Integer` | `NOT NULL` | 是否ST股（1是，0否） |
| `time` | `String(15)` | | 交易所行情时间（仅分钟级数据） |
| `created_at` | `DateTime(timezone=True)` | `DEFAULT CURRENT_TIMESTAMP` | 创建时间 |

## 4. 系统功能实现

### 4.1 数据获取模块

#### 4.1.1 证券基本资料获取

- **功能**：从 baostock 获取证券基本资料，并和数据库中的数据进行对比。新增的进行插入，已有的数据如有变化则进行更新。
- **实现**：`update_stock_basic` 函数，通过 baostock API 获取证券基本资料，然后使用 SQLAlchemy ORM 进行数据库操作。
- **定时**：每周日晚10点运行。

#### 4.1.2 K线数据获取

- **功能**：从 baostock 获取 A 股的历史 K 线数据。系统需要获取到上一次这个证券的 K 线数据是什么时候的，并从这个时间开始获取数据。
- **实现**：`update_stock_k_data` 函数，通过 baostock API 获取 K 线数据，然后使用 SQLAlchemy ORM 进行数据库操作。
- **并行处理**：使用 `ThreadPoolExecutor` 实现并行下载，提高效率。
- **API 请求限制**：实现了全局 API 请求计数器，避免超过 baostock 的每日请求限制（默认 70000 次）。
- **定时**：根据不同的 K 线类型，在不同的时间运行。

### 4.2 定时任务模块

- **功能**：管理系统的定时任务，包括证券基本资料更新和 K 线数据更新。
- **实现**：使用 APScheduler 库实现定时任务管理。
- **任务配置**：在 `config.py` 中配置任务的运行时间和启用状态。
- **启用开关**：为每个任务添加了启用开关，默认情况下，分钟级 K 线任务不启用，其他任务启用。
- **API 限额重置**：每天凌晨 0 点自动重置 API 请求计数器，确保系统在新的一天可以继续正常请求 baostock API。

### 4.3 数据导出模块

- **功能**：根据证券代码、开始日期、结束日期、K 线类型和复权类型导出数据到 CSV 文件。
- **实现**：`export_k_data_to_csv` 函数，通过 SQLAlchemy ORM 查询数据，然后使用 pandas 库将数据转换为 CSV 文件。
- **命令行接口**：通过 `main.py` 中的命令行接口调用导出功能。

### 4.4 数据库初始化模块

- **功能**：自动检测数据库是否存在，如果不存在则创建，然后创建所有表结构。
- **实现**：`init_db` 函数，通过 SQLAlchemy ORM 自动创建表结构。
- **数据库创建**：`create_database_if_not_exists` 函数，自动检测并创建数据库。

### 4.5 测试模块

- **功能**：测试系统的各个模块和功能，确保系统的正确性和可靠性。
- **实现**：使用 pytest 库实现测试。
- **测试案例**：
  - `test_baostock_api.py`：测试 baostock API 调用功能
  - `test_database.py`：测试数据库连接和初始化功能
  - `test_models.py`：测试数据库模型的定义和使用
  - `test_tasks.py`：测试定时任务的功能
  - `test_utils.py`：测试工具函数的功能，特别是导出功能
  - `test_main.py`：测试命令行接口的功能

### 4.6 日志模块

- **功能**：记录系统的运行状态和错误信息。
- **实现**：使用 Python 的 logging 模块实现日志系统。
- **日志文件**：每天生成一个独立的日志文件，格式为 `qfin_data_yyyyMMdd.log`。
- **日志格式**：时间戳 模块 级别 - 日志信息。

## 5. 配置管理

### 5.1 环境变量配置

系统使用 `.env` 文件管理环境变量，主要包括：

- `DATABASE_URL`：数据库连接 URL
- `MAX_WORKERS`：最大并行下载数量
- `API_REQUEST_LIMIT`：每日 API 请求限制
- `LOG_LEVEL`：日志级别

### 5.2 配置文件

系统使用 `config.py` 文件管理配置，主要包括：

- `DATABASE_CONFIG`：数据库配置
- `PARALLEL_CONFIG`：并行下载配置
- `API_CONFIG`：API 请求限制配置
- `LOG_CONFIG`：日志配置
- `SCHEDULER_CONFIG`：定时任务配置

## 6. 运行管理

### 6.1 启动服务

使用以下命令启动服务：

```bash
python main.py start
```

服务将在后台持续运行，并按照设定的时间执行定时任务。

### 6.2 导出数据

使用以下命令导出数据：

```bash
python main.py export --code 600000.SH --start-date 2026-01-01 --end-date 2026-04-02 --frequency d --adjustflag 3
```

### 6.3 停止服务

按 `Ctrl+C` 停止服务。

## 7. 性能优化

1. **数据库优化**：
   - 为不同类型的 K 线数据和不同的复权类型创建了单独的表，减少了单表的数据量。
   - 使用索引提高查询性能。

2. **并行处理**：
   - 使用线程池并行下载 K 线数据，提高了数据获取的效率。

3. **API 请求限制**：
   - 实现了全局 API 请求计数器，避免超过 baostock 的每日请求限制。

4. **增量更新**：
   - 只获取最新的数据，减少了 API 请求次数和数据处理量。

## 8. 扩展性

1. **数据类型扩展**：
   - 可以通过添加新的模型和表来支持其他类型的金融数据。

2. **数据源扩展**：
   - 可以通过添加新的 API 调用模块来支持其他数据源。

3. **功能扩展**：
   - 可以通过添加新的函数和模块来扩展系统的功能，如数据分析、可视化等。

## 9. 注意事项

1. **网络连接**：
   - 系统需要稳定的网络连接，以确保能够从 baostock 获取数据。

2. **数据库连接**：
   - 系统需要正确配置数据库连接信息，以确保能够正常连接到 PostgreSQL 数据库。

3. **API 请求限制**：
   - 系统需要遵守 baostock 的 API 请求限制，避免超过每日请求次数。

4. **定时任务**：
   - 系统需要确保在定时任务运行时，服务处于运行状态。

## 10. 未来优化方向

1. **数据缓存**：
   - 实现数据缓存机制，减少 API 请求次数和数据库查询次数。

2. **数据验证**：
   - 增加数据验证机制，确保数据的准确性和完整性。

3. **监控系统**：
   - 实现监控系统，实时监控系统的运行状态和数据获取情况。

4. **自动化部署**：
   - 实现自动化部署脚本，简化系统的部署和维护。

5. **Web 界面**：
   - 开发 Web 界面，方便用户管理和查询数据。

## 11. 总结

本项目是一个功能完善的金融数据管理系统，能够自动从 baostock 获取金融数据并存储到 PostgreSQL 数据库中。系统支持定时任务功能，能够按照设定的时间自动更新数据。同时，系统还提供了数据导出功能，方便用户导出数据进行分析和处理。

系统采用了模块化的设计，具有良好的扩展性和可维护性。通过合理的数据库设计和并行处理，系统能够高效地处理大量的金融数据。

未来，系统可以通过添加更多的功能和优化性能，进一步提高系统的实用性和可靠性。