# qfin_data 项目 Code Wiki

## 目录

1. [项目概述](#1-项目概述)
2. [项目架构](#2-项目架构)
3. [目录结构](#3-目录结构)
4. [核心模块详解](#4-核心模块详解)
5. [数据库设计](#5-数据库设计)
6. [定时任务系统](#6-定时任务系统)
7. [关键类与函数说明](#7-关键类与函数说明)
8. [依赖关系](#8-依赖关系)
9. [配置说明](#9-配置说明)
10. [项目运行方式](#10-项目运行方式)
11. [数据导出功能](#11-数据导出功能)
12. [日志系统](#12-日志系统)

---

## 1. 项目概述

### 1.1 项目简介

**qfin_data** 是一个基于 `baostock` 库的金融数据存储和管理系统，用于从 baostock 获取 A 股金融数据并持久化存储到 **DuckDB** 数据库中。

### 1.2 主要功能

| 功能 | 描述 | 运行频率 |
|------|------|----------|
| 证券基本资料更新 | 获取并更新股票基本信息（代码、名称、上市日期等） | 每周日晚 22:00 |
| 日线数据更新 | 获取 A 股日 K 线数据 | 每天晚 19:00 |
| 周线数据更新 | 获取 A 股周 K 线数据 | 每周六晚 19:00 |
| 月线数据更新 | 获取 A 股月 K 线数据 | 每月1日晚 19:00 |
| 分钟线数据更新 | 获取 5/15/30/60 分钟 K 线数据 | 可配置（默认禁用） |

### 1.3 技术栈

- **Python 3.12+** - 编程语言
- **baostock** - 免费开源的金融数据接口
- **pandas** - 数据处理与分析
- **SQLAlchemy** - Python ORM 框架
- **DuckDB** - 嵌入式分析型数据库
- **duckdb-engine** - SQLAlchemy DuckDB 方言
- **APScheduler** - 定时任务调度
- **python-dotenv** - 环境变量管理

---

## 2. 项目架构

```
┌─────────────────────────────────────────────────────────────────┐
│                        qfin_data 架构                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────┐     ┌──────────────┐     ┌─────────────────┐  │
│  │  main.py    │────▶│   config.py  │────▶│    .env         │  │
│  │ (入口程序)   │     │  (配置管理)   │     │ (环境变量)       │  │
│  └─────────────┘     └──────────────┘     └─────────────────┘  │
│         │                   │                                    │
│         ▼                   ▼                                    │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │                      src/                                │   │
│  │  ┌─────────────┐  ┌──────────────┐  ┌─────────────────┐  │   │
│  │  │baostock_api │  │   tasks.py   │  │   database.py   │  │   │
│  │  │ (数据获取)   │  │ (定时任务)    │  │ (数据库连接)    │  │   │
│  │  └─────────────┘  └──────────────┘  └─────────────────┘  │   │
│  │  ┌─────────────┐  ┌──────────────┐                      │   │
│  │  │  models.py │  │   utils.py    │                      │   │
│  │  │ (数据模型)   │  │ (工具函数)    │                      │   │
│  │  └─────────────┘  └──────────────┘                      │   │
│  └─────────────────────────────────────────────────────────┘   │
│                              │                                   │
│                              ▼                                   │
│                      ┌──────────────┐                            │
│                      │    DuckDB    │                            │
│                      │   Database   │                            │
│                      └──────────────┘                            │
└─────────────────────────────────────────────────────────────────┘
```

### 2.1 数据流

```
baostock API ──▶ BaostockAPI ──▶ pandas DataFrame ──▶ SQLAlchemy ORM ──▶ DuckDB
                    (src/)            (内存)                (src/)           (持久化)
```

---

## 3. 目录结构

```
qfin_data/
├── src/                          # 源代码目录
│   ├── __init__.py              # 包初始化文件
│   ├── config.py                # 配置管理模块
│   ├── database.py              # 数据库连接与初始化
│   ├── models.py                # 数据库模型定义
│   ├── baostock_api.py          # baostock API 封装
│   ├── tasks.py                 # 定时任务定义
│   └── utils.py                 # 工具函数
├── tests/                        # 测试目录
│   ├── conftest.py              # pytest 配置
│   ├── test_baostock_api.py     # API 测试
│   ├── test_database.py         # 数据库测试
│   ├── test_models.py           # 模型测试
│   ├── test_tasks.py            # 任务测试
│   ├── test_utils.py            # 工具函数测试
│   └── test_main.py             # 主程序测试
├── reference/                    # 参考文档
│   ├── 证券基本资料.md           # baostock 基本资料文档
│   └── A股K线数据.md             # baostock K 线数据文档
├── .trae/documents/              # 项目设计文档
│   ├── qfin_data_design.md
│   └── qfin_data_implementation_plan.md
├── logs/                         # 日志目录（运行时自动创建）
├── exports/                      # 导出文件目录（运行时自动创建）
├── main.py                       # 主程序入口
├── pyproject.toml               # 项目依赖配置
├── uv.lock                      # uv 锁文件
├── .env                         # 环境变量配置
├── .gitignore                   # Git 忽略文件
├── .python-version              # Python 版本指定
└── README.md                    # 项目说明
```

---

## 4. 核心模块详解

### 4.1 config.py - 配置管理

**文件路径**: [src/config.py](file:///workspace/qfin_data/src/config.py)

**职责**: 集中管理系统所有配置，包括数据库连接、定时任务调度、并行下载和日志配置。

**主要配置项**:

```python
# DuckDB 数据库配置
DUCKDB_PATH = os.getenv('DUCKDB_PATH', 'data/qfin_data.duckdb')
DATABASE_URL = f"duckdb:///{DUCKDB_PATH}"

DATABASE_CONFIG = {
    'path': DUCKDB_PATH,
    'database': os.path.basename(DUCKDB_PATH)
}

# 定时任务配置
SCHEDULER_CONFIG = {
    'stock_basic_update': {'cron': '0 22 * * 0', 'enabled': True},      # 周日 22:00
    'stock_k_data_daily_update': {'cron': '0 19 * * *', 'enabled': True},  # 每天 19:00
    # ... 其他任务配置
}

# 并行下载配置
PARALLEL_CONFIG = {
    'max_workers': int(os.getenv('MAX_WORKERS', '5')),      # 最大并行数
    'api_request_limit': int(os.getenv('API_REQUEST_LIMIT', '70000'))  # API 每日限制
}
```

### 4.2 database.py - 数据库管理

**文件路径**: [src/database.py](file:///workspace/qfin_data/src/database.py)

**职责**: 管理数据库连接、会话创建和数据库初始化。适配 DuckDB 特性，使用原生 SQL 创建表结构。

**核心函数**:

| 函数名 | 描述 |
|--------|------|
| `get_db()` | 生成器函数，提供数据库会话，使用后自动关闭 |
| `ensure_data_directory()` | 确保数据目录存在，自动创建 |
| `init_db()` | 初始化数据库，创建所有表结构 |
| `_create_k_data_tables()` | 创建 K 线数据表的辅助函数 |

**连接模式**:

```python
# 全局引擎和会话工厂
engine = create_engine(
    DATABASE_URL,
    connect_args={"read_only": False},
    pool_pre_ping=True
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

**DuckDB 适配说明**:
- 使用 `duckdb:///` 前缀的连接字符串
- 自动创建数据目录
- 使用原生 SQL 创建表（绕过 SQLAlchemy 的 SERIAL 类型限制）
- 支持 DuckDB 的序列（Sequence）作为自增主键

### 4.3 models.py - 数据模型

**文件路径**: [src/models.py](file:///workspace/qfin_data/src/models.py)

**职责**: 定义 SQLAlchemy ORM 模型，映射数据库表结构。

**模型层次**:

```
Base (declarative_base)
├── StockBasic (证券基本资料表)
└── StockKData (K线数据基类 - 抽象)
    ├── StockKDataDailyRaw/Forward/Backward (日线)
    ├── StockKDataWeeklyRaw/Forward/Backward (周线)
    ├── StockKDataMonthlyRaw/Forward/Backward (月线)
    ├── StockKData5MinRaw/Forward/Backward (5分钟)
    ├── StockKData15MinRaw/Forward/Backward (15分钟)
    ├── StockKData30MinRaw/Forward/Backward (30分钟)
    └── StockKData60MinRaw/Forward/Backward (60分钟)
```

**设计特点**:
- 24 个 K 线数据表，支持 7 种频率 × 3 种复权类型
- 抽象基类 `StockKData` 共享通用字段
- 分钟级 K 线表额外包含 `time` 字段

### 4.4 baostock_api.py - API 封装

**文件路径**: [src/baostock_api.py](file:///workspace/qfin_data/src/baostock_api.py)

**职责**: 封装 baostock API 调用，提供登录/登出和数据分析查询功能。

**核心类**: `BaostockAPI`

| 方法 | 描述 |
|------|------|
| `login()` | 登录 baostock 系统 |
| `logout()` | 登出 baostock 系统 |
| `get_stock_basic()` | 获取证券基本资料 |
| `get_stock_k_data()` | 获取 A 股历史 K 线数据 |

**get_stock_k_data 参数说明**:

| 参数 | 类型 | 描述 | 可选值 |
|------|------|------|--------|
| `code` | str | 证券代码 | 如 `sh.600000`、`sz.000001` |
| `start_date` | str | 开始日期 | 格式 `YYYY-MM-DD` |
| `end_date` | str | 结束日期 | 格式 `YYYY-MM-DD` |
| `frequency` | str | K 线类型 | `d`(日)、`w`(周)、`m`(月)、`5/15/30/60`(分钟) |
| `adjustflag` | str | 复权类型 | `1`(后复权)、`2`(前复权)、`3`(不复权) |

### 4.5 tasks.py - 定时任务

**文件路径**: [src/tasks.py](file:///workspace/qfin_data/src/tasks.py)

**职责**: 定义和管理定时任务，包括证券基本资料更新和 K 线数据更新。

**核心函数**:

| 函数名 | 描述 |
|--------|------|
| `update_stock_basic()` | 更新证券基本资料 |
| `update_stock_k_data(frequency)` | 更新指定频率的 K 线数据 |
| `process_stock_k_data(stock, frequency, adjustflag)` | 处理单只股票的 K 线数据 |
| `setup_scheduler()` | 配置并返回调度器实例 |

**并行处理**:

```python
# 使用线程池并行处理
with ThreadPoolExecutor(max_workers=PARALLEL_CONFIG['max_workers']) as executor:
    future_to_stock = {
        executor.submit(process_stock_k_data, stock, frequency, adjustflag): stock
        for stock in stocks
    }
```

**API 请求控制**:

```python
# 全局计数器
api_request_count = 0

# 检查是否超限
def is_api_request_limit_exceeded():
    return api_request_count >= PARALLEL_CONFIG['api_request_limit']
```

### 4.6 utils.py - 工具函数

**文件路径**: [src/utils.py](file:///workspace/qfin_data/src/utils.py)

**职责**: 提供通用工具函数，包括日志设置和数据导出。

**核心函数**:

| 函数名 | 描述 |
|--------|------|
| `setup_logger()` | 配置日志系统，返回 logger 实例 |
| `get_k_data_model(frequency, adjustflag)` | 根据频率和复权类型获取对应的模型类 |
| `export_k_data_to_csv()` | 导出 K 线数据到 CSV 文件 |

---

## 5. 数据库设计

### 5.1 证券基本资料表 (stock_basic)

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| `code` | VARCHAR(10) | **PK** | 证券代码，如 `sh.600000` |
| `code_name` | VARCHAR(50) | NOT NULL | 证券名称 |
| `ipo_date` | DATE | - | 上市日期 |
| `out_date` | DATE | - | 退市日期 |
| `type` | INTEGER | NOT NULL | 类型：1=股票、2=指数、3=其它、4=可转债、5=ETF |
| `status` | INTEGER | NOT NULL | 状态：1=上市、0=退市 |
| `updated_at` | TIMESTAMPTZ | DEFAULT NOW() | 最后更新时间 |

### 5.2 K 线数据表结构

所有 K 线数据表继承自 `StockKData` 基类，共享以下字段：

| 字段名 | 数据类型 | 约束 | 说明 |
|--------|----------|------|------|
| `id` | INTEGER | **PK, AUTO** | 主键 |
| `date` | DATE | NOT NULL | 交易日期 |
| `code` | VARCHAR(10) | NOT NULL | 证券代码 |
| `open` | NUMERIC(10,4) | NOT NULL | 开盘价 |
| `high` | NUMERIC(10,4) | NOT NULL | 最高价 |
| `low` | NUMERIC(10,4) | NOT NULL | 最低价 |
| `close` | NUMERIC(10,4) | NOT NULL | 收盘价 |
| `preclose` | NUMERIC(10,4) | - | 前收盘价 |
| `volume` | BIGINT | NOT NULL | 成交量（股） |
| `amount` | NUMERIC(20,4) | NOT NULL | 成交额（元） |
| `turn` | NUMERIC(10,6) | - | 换手率(%) |
| `tradestatus` | INTEGER | NOT NULL | 交易状态：1=正常、0=停牌 |
| `pct_chg` | NUMERIC(10,6) | - | 涨跌幅(%) |
| `is_st` | INTEGER | NOT NULL | 是否ST：1=是、0=否 |
| `created_at` | TIMESTAMPTZ | DEFAULT NOW() | 创建时间 |

**分钟级 K 线额外字段**:

| 字段名 | 数据类型 | 说明 |
|--------|----------|------|
| `time` | VARCHAR(15) | 交易所行情时间，格式 `YYYYMMDDHHMMSSsss` |

### 5.3 K 线数据表一览

| 频率 | 不复权 (Raw) | 前复权 (Forward) | 后复权 (Backward) |
|------|-------------|-----------------|------------------|
| 日线 | `stock_k_data_daily_raw` | `stock_k_data_daily_forward` | `stock_k_data_daily_backward` |
| 周线 | `stock_k_data_weekly_raw` | `stock_k_data_weekly_forward` | `stock_k_data_weekly_backward` |
| 月线 | `stock_k_data_monthly_raw` | `stock_k_data_monthly_forward` | `stock_k_data_monthly_backward` |
| 5分钟 | `stock_k_data_5min_raw` | `stock_k_data_5min_forward` | `stock_k_data_5min_backward` |
| 15分钟 | `stock_k_data_15min_raw` | `stock_k_data_15min_forward` | `stock_k_data_15min_backward` |
| 30分钟 | `stock_k_data_30min_raw` | `stock_k_data_30min_forward` | `stock_k_data_30min_backward` |
| 60分钟 | `stock_k_data_60min_raw` | `stock_k_data_60min_forward` | `stock_k_data_60min_backward` |

---

## 6. 定时任务系统

### 6.1 任务配置

系统使用 APScheduler 的 `BackgroundScheduler` 作为调度器，支持 cron 表达式配置。

| 任务 ID | 描述 | Cron 表达式 | 默认状态 |
|---------|------|-------------|----------|
| `update_stock_basic` | 证券基本资料更新 | `0 22 * * 0` (周日 22:00) | **启用** |
| `update_stock_k_data_daily` | 日线数据更新 | `0 19 * * *` (每天 19:00) | **启用** |
| `update_stock_k_data_weekly` | 周线数据更新 | `0 19 * * 6` (周六 19:00) | **启用** |
| `update_stock_k_data_monthly` | 月线数据更新 | `0 19 1 * *` (每月1日 19:00) | **启用** |
| `update_stock_k_data_5min` | 5分钟数据更新 | `0 20 * * *` | 禁用 |
| `update_stock_k_data_15min` | 15分钟数据更新 | `0 21 * * *` | 禁用 |
| `update_stock_k_data_30min` | 30分钟数据更新 | `0 22 * * *` | 禁用 |
| `update_stock_k_data_60min` | 60分钟数据更新 | `0 23 * * *` | 禁用 |

### 6.2 增量更新策略

K 线数据更新采用增量方式：

1. **查询最新日期**: 从数据库获取该股票当前最新的 K 线日期
2. **计算起始日期**: `最新日期 + 1天`
3. **获取新数据**: 从 baostock 获取 `起始日期` 到 `当前日期` 的数据
4. **批量入库**: 去重后批量插入新数据

```python
# 确定开始日期
if latest_k_data:
    start_date = (latest_k_data.date + timedelta(days=1)).strftime('%Y-%m-%d')
else:
    # 无历史数据，从上市日期或2015-01-01开始
    start_date = stock.ipo_date.strftime('%Y-%m-%d') if stock.ipo_date else '2015-01-01'
```

---

## 7. 关键类与函数说明

### 7.1 BaostockAPI 类

```python
class BaostockAPI:
    """baostock API 调用封装类"""
    
    def __init__(self):
        self.logged_in = False  # 登录状态标记
    
    def login(self) -> bool:
        """登录 baostock 系统"""
        # 调用 bs.login()
        # 成功时设置 self.logged_in = True
        # 失败时抛出异常
    
    def logout(self) -> None:
        """登出 baostock 系统"""
        # 调用 bs.logout()
        # 重置 self.logged_in = False
    
    def get_stock_basic(self) -> pd.DataFrame | None:
        """获取证券基本资料"""
        # 返回字段: code, code_name, ipoDate, outDate, type, status
    
    def get_stock_k_data(
        self, 
        code: str, 
        start_date: str, 
        end_date: str, 
        frequency: str = "d", 
        adjustflag: str = "3"
    ) -> pd.DataFrame | None:
        """获取 K 线历史数据"""
        # 日线/周线/月线字段: date, code, open, high, low, close, preclose, 
        #                     volume, amount, adjustflag, turn, tradestatus, pctChg, isST
        # 分钟线字段: date, time, code, open, high, low, close, volume, amount, adjustflag
```

### 7.2 任务处理函数

```python
def update_stock_basic() -> None:
    """
    更新证券基本资料
    
    流程:
    1. 调用 BaostockAPI.get_stock_basic() 获取数据
    2. 遍历每条记录
    3. 如已存在则更新，不存在则插入
    4. 提交事务
    """

def update_stock_k_data(frequency: str = "d") -> None:
    """
    更新指定频率的 K 线数据
    
    参数:
        frequency: K 线频率 ('d', 'w', 'm', '5', '15', '30', '60')
    
    流程:
    1. 重置 API 请求计数器
    2. 获取所有上市股票列表
    3. 对每种复权类型分别处理:
       - 使用线程池并行获取数据
       - 收集所有 K 线数据
       - 批量插入数据库
    """

def process_stock_k_data(
    stock: StockBasic, 
    frequency: str = "d", 
    adjustflag: str = "3"
) -> list[dict]:
    """
    处理单只股票的 K 线数据
    
    返回:
        处理成功的数据字典列表，失败返回空列表
    """
```

### 7.3 工具函数

```python
def setup_logger() -> logging.Logger:
    """
    配置日志系统
    
    特性:
    - 按天轮转日志文件
    - 保留最近 30 天的日志
    - 同时输出到控制台和文件
    """

def get_k_data_model(frequency: str, adjustflag: str):
    """
    根据频率和复权类型获取对应的 ORM 模型类
    
    参数:
        frequency: 'd', 'w', 'm', '5', '15', '30', '60'
        adjustflag: '1'(后复权), '2'(前复权), '3'(不复权)
    
    返回:
        对应的 SQLAlchemy 模型类
    """

def export_k_data_to_csv(
    code: str,
    start_date: str,
    end_date: str,
    frequency: str,
    adjustflag: str
) -> str | None:
    """
    导出 K 线数据到 CSV 文件
    
    返回:
        成功返回文件路径，失败返回 None
    """
```

---

## 8. 依赖关系

### 8.1 项目依赖 (pyproject.toml)

```toml
[project]
name = "qfin-data"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "baostock",         # 免费金融数据 API
    "pandas",           # 数据处理
    "sqlalchemy>=2.0",  # ORM 框架
    "duckdb>=1.0.0",    # 嵌入式分析型数据库
    "duckdb-engine>=0.17.0",  # SQLAlchemy DuckDB 方言
    "APScheduler",      # 定时任务
    "python-dotenv"     # 环境变量
]

[tool.uv]
index-url = "https://pypi.tuna.tsinghua.edu.cn/simple"
```

### 8.2 依赖关系图

```
┌─────────────────────────────────────────────────────────────┐
│                        main.py                               │
│                    (命令行入口)                               │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                         src/                                 │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────┐  │
│  │  config.py  │    │  utils.py   │    │  database.py    │  │
│  │             │    │             │    │                 │  │
│  │ ┌─────────┐ │    │ ┌─────────┐ │    │ ┌─────────────┐ │  │
│  │ │ python- │ │    │ │ logging │ │    │ │  sqlalchemy │ │  │
│  │ │ dotenv  │ │    │ │         │ │    │ │  duckdb     │ │  │
│  │ └─────────┘ │    │ └─────────┘ │    │ └─────────────┘ │  │
│  └─────────────┘    └─────────────┘    └─────────────────┘  │
│                              │                    │          │
│  ┌─────────────┐             │             ┌─────┴─────┐   │
│  │baostock_api │             │             │   DuckDB   │   │
│  │             │             │             │ (嵌入式库) │   │
│  │ ┌─────────┐ │    ┌─────────────┐        └───────────┘   │
│  │ │ baostock│ │    │   tasks.py  │                         │
│  │ └─────────┘ │    │             │                         │
│  └─────────────┘    │ ┌─────────┐ │    ┌─────────────────┐  │
│                     │ │APScheduler│ │    │   models.py    │  │
│                     │ └─────────┘ │    │                 │  │
│                     │ ┌─────────┐ │    │ ┌─────────────┐ │  │
│                     │ │ThreadPool│ │    │ │  sqlalchemy │ │  │
│                     │ │ Executor │ │    │ └─────────────┘ │  │
│                     │ └─────────┘ │    └─────────────────┘  │
│                     └─────────────┘                          │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │   pandas       │
                    │ (数据处理)       │
                    └─────────────────┘
```

---

## 9. 配置说明

### 9.1 环境变量 (.env)

```bash
# DuckDB 数据库配置
DUCKDB_PATH=data/qfin_data.duckdb  # 数据库文件路径

# 并行下载配置
MAX_WORKERS=5                 # 最大并行下载线程数
API_REQUEST_LIMIT=70000       # 每日 API 请求限制

# 日志配置
LOG_LEVEL=INFO                # 日志级别: DEBUG, INFO, WARNING, ERROR
LOG_FILE=qfin_data.log        # 日志文件名模式
```

### 9.2 配置优先级

1. **环境变量** (.env) > **默认值** (config.py 中 os.getenv 的第二个参数)

### 9.3 DuckDB 配置特点

- **零配置**: DuckDB 无需安装数据库服务，开箱即用
- **嵌入式**: 数据库文件直接存储在本地文件系统
- **文件路径**: 通过 `DUCKDB_PATH` 环境变量指定，默认 `data/qfin_data.duckdb`
- **自动创建**: 数据目录和数据库文件会在首次运行时自动创建

---

## 10. 项目运行方式

### 10.1 环境准备

```bash
# 1. 克隆项目（切换到 duckdb 分支）
git clone https://github.com/A1eXFei/qfin_data.git
cd qfin_data
git checkout feature/duckdb

# 2. 安装依赖（使用 uv）
uv sync

# 3. 配置环境变量（可选，使用默认配置）
# 编辑 .env 文件，设置 DUCKDB_PATH

# 4. 无需安装数据库服务！DuckDB 自动创建数据文件
```

### 10.2 启动服务

```bash
# 启动后台服务
python main.py start
```

**输出示例**:
```
正在初始化数据库...
数据库表结构初始化成功
正在设置定时任务...
已添加证券基本资料更新任务
已添加 A 股日线数据更新任务
已添加 A 股周线数据更新任务
已添加 A 股月线数据更新任务
正在启动服务...
服务已启动，按 Ctrl+C 停止
```

### 10.3 停止服务

```bash
# 按 Ctrl+C 或发送 SIGTERM 信号
```

服务会优雅停止，自动关闭调度器。

### 10.4 命令行帮助

```bash
python main.py --help
```

输出:
```
usage: 金融数据管理工具 [-h] {start,export} ...

positional arguments:
  {start,export}  可用命令
    start         启动服务
    export        导出 K 线数据到 CSV
```

---

## 11. 数据导出功能

### 11.1 使用方法

```bash
python main.py export \
    --code 600000.SH \
    --start-date 2026-01-01 \
    --end-date 2026-04-02 \
    --frequency d \
    --adjustflag 3
```

### 11.2 参数说明

| 参数 | 必填 | 描述 | 可选值 |
|------|------|------|--------|
| `--code` | 是 | 证券代码 | 如 `600000.SH`、`000001.SZ` |
| `--start-date` | 是 | 开始日期 | 格式 `YYYY-MM-DD` |
| `--end-date` | 是 | 结束日期 | 格式 `YYYY-MM-DD` |
| `--frequency` | 是 | K 线类型 | `d`(日)、`w`(周)、`m`(月)、`5/15/30/60`(分钟) |
| `--adjustflag` | 是 | 复权类型 | `1`(后复权)、`2`(前复权)、`3`(不复权) |

### 11.3 输出文件

导出的 CSV 文件保存到 `exports/` 目录，命名格式:

```
{code}_{frequency}_adjust{adjustflag}_{start_date}_{end_date}_{timestamp}.csv
```

**示例**: `exports/600000.SH_d_adjust3_2026-01-01_2026-04-02_20260402153000.csv`

---

## 12. 日志系统

### 12.1 日志配置

```python
LOG_CONFIG = {
    'level': os.getenv('LOG_LEVEL', 'INFO'),
    'file_pattern': os.getenv('LOG_FILE_PATTERN', 'qfin_data_{date}.log'),
    'format': '%(asctime)s %(module)s:%(lineno)d %(levelname)s - %(message)s'
}
```

### 12.2 日志文件

- **位置**: `logs/` 目录
- **命名**: `qfin_data_YYYYMMDD.log`
- **轮转**: 每天午夜自动创建新文件
- **保留**: 最近 30 天

### 12.3 日志格式

```
2026-04-02 19:00:00,123 tasks:73 INFO - 开始更新 A 股 d K 线数据: 2026-04-02 19:00:00.123456
2026-04-02 19:00:01,456 tasks:156 INFO - 共 5000 只股票需要更新 d K 线数据
2026-04-02 19:00:05,789 baostock_api:34 INFO - baostock 登录成功
```

---

## 附录 A: 常见问题

### Q1: 数据库连接失败
- **DuckDB 无需服务**: 确保 `data/` 目录存在且有写入权限
- 确认 `.env` 中的 `DUCKDB_PATH` 配置正确
- 检查数据目录路径是否有效

### Q2: API 请求超限
- 系统内置 API 请求计数器，默认限制 70000 次/天
- 可通过调整 `API_REQUEST_LIMIT` 环境变量修改限制
- 建议在非高峰时段运行任务

### Q3: 数据缺失
- 股票停牌时 K 线数据可能为空
- 检查网络连接稳定性
- 查看日志文件排查具体原因

---

## 附录 B: 扩展指南

### B1: 添加新的 K 线频率

1. 在 `models.py` 中定义新的模型类
2. 在 `tasks.py` 中添加对应的更新函数
3. 在 `config.py` 的 `SCHEDULER_CONFIG` 中添加任务配置
4. 更新 `utils.py` 中的 `get_k_data_model()` 函数

### B2: 添加新的数据源

参考 `baostock_api.py` 的实现，创建新的 API 封装类。

---

*文档生成时间: 2026-05-07*
