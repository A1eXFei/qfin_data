# qfin_data 项目实现计划

## 1. 项目概述

本项目基于 baostock 库，用于存储和管理从 baostock 获取的金融数据并存储到 PostgreSQL 数据库中。项目需要保持后台持续运行，并实现定时任务功能，定时从 baostock 获取数据并存储到数据库中。

## 2. 实现计划

### [ ] 任务 1: 项目依赖配置
- **优先级**: P0
- **依赖**: 无
- **描述**:
  - 配置项目依赖，包括 baostock、pandas、psycopg2-binary、APScheduler 等
  - 更新 pyproject.toml 文件
- **成功标准**:
  - 项目依赖配置完成，可通过 uv 安装所有依赖
- **测试要求**:
  - `programmatic` TR-1.1: 运行 `uv install` 命令无错误
  - `programmatic` TR-1.2: 运行 `import baostock`、`import pandas`、`import psycopg2`、`import APScheduler` 无错误

### [ ] 任务 2: 数据库表结构设计与创建
- **优先级**: P0
- **依赖**: 任务 1
- **描述**:
  - 根据 baostock 库的返回数据结构，设计 PostgreSQL 数据库表结构
  - 创建证券基本资料表 (stock_basic)
  - 创建 A 股 K 线数据表 (stock_k_data)
  - 实现数据库连接和初始化功能
- **成功标准**:
  - 数据库表结构创建完成
  - 数据库连接功能正常
- **测试要求**:
  - `programmatic` TR-2.1: 运行数据库初始化脚本无错误
  - `programmatic` TR-2.2: 数据库表结构符合设计要求

### [ ] 任务 3: 证券基本资料获取和更新功能
- **优先级**: P1
- **依赖**: 任务 2
- **描述**:
  - 实现从 baostock 获取证券基本资料的功能
  - 实现数据对比和更新逻辑（新增的插入，已有的数据如有变化则更新）
  - 实现错误处理和日志记录
- **成功标准**:
  - 能够正确获取证券基本资料
  - 能够正确处理新增和更新逻辑
- **测试要求**:
  - `programmatic` TR-3.1: 运行证券基本资料获取功能无错误
  - `programmatic` TR-3.2: 数据库中证券基本资料数据正确

### [ ] 任务 4: A 股 K 线数据获取和更新功能
- **优先级**: P1
- **依赖**: 任务 2
- **描述**:
  - 实现从 baostock 获取 A 股历史 K 线数据的功能
  - 实现获取上一次数据时间的逻辑
  - 实现从上次时间开始获取数据的功能
  - 实现数据存储到数据库的功能
  - 实现错误处理和日志记录
- **成功标准**:
  - 能够正确获取 A 股 K 线数据
  - 能够正确处理增量更新逻辑
- **测试要求**:
  - `programmatic` TR-4.1: 运行 A 股 K 线数据获取功能无错误
  - `programmatic` TR-4.2: 数据库中 A 股 K 线数据正确

### [ ] 任务 5: 定时任务配置
- **优先级**: P1
- **依赖**: 任务 3, 任务 4
- **描述**:
  - 配置定时任务框架 (APScheduler)
  - 配置证券基本资料更新任务（每周日晚10点）
  - 配置 A 股 K 线数据更新任务（每天凌晨1点）
  - 实现后台持续运行功能
- **成功标准**:
  - 定时任务配置完成
  - 后台服务能够持续运行
- **测试要求**:
  - `programmatic` TR-5.1: 服务启动无错误
  - `programmatic` TR-5.2: 定时任务能够按计划执行

### [ ] 任务 6: 主程序整合与测试
- **优先级**: P2
- **依赖**: 任务 3, 任务 4, 任务 5
- **描述**:
  - 整合所有功能到主程序
  - 实现服务启动和停止功能
  - 进行整体功能测试
- **成功标准**:
  - 主程序能够正常启动和运行
  - 所有功能正常工作
- **测试要求**:
  - `programmatic` TR-6.1: 主程序启动无错误
  - `programmatic` TR-6.2: 所有定时任务能够正常执行

## 3. 技术实现细节

### 3.1 数据库表结构设计

使用 SQLAlchemy ORM 定义表结构：

#### 证券基本资料表 (StockBasic)
```python
from sqlalchemy import Column, String, Integer, Date, DateTime
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class StockBasic(Base):
    __tablename__ = 'stock_basic'
    
    code = Column(String(10), primary_key=True, comment='证券代码')
    code_name = Column(String(50), nullable=False, comment='证券名称')
    ipo_date = Column(Date, comment='上市日期')
    out_date = Column(Date, comment='退市日期')
    type = Column(Integer, nullable=False, comment='证券类型（1：股票，2：指数，3：其它，4：可转债，5：ETF）')
    status = Column(Integer, nullable=False, comment='上市状态（1：上市，0：退市）')
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment='更新时间')
```

#### A 股 K 线数据表 (StockKData)
```python
from sqlalchemy import Column, String, Integer, Date, DateTime, Numeric, BigInteger
from sqlalchemy.sql import func

class StockKData(Base):
    __tablename__ = 'stock_k_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True, comment='主键')
    date = Column(Date, nullable=False, comment='交易所行情日期')
    code = Column(String(10), nullable=False, comment='证券代码')
    open = Column(Numeric(10, 4), nullable=False, comment='开盘价')
    high = Column(Numeric(10, 4), nullable=False, comment='最高价')
    low = Column(Numeric(10, 4), nullable=False, comment='最低价')
    close = Column(Numeric(10, 4), nullable=False, comment='收盘价')
    preclose = Column(Numeric(10, 4), comment='前收盘价')
    volume = Column(BigInteger, nullable=False, comment='成交量（股）')
    amount = Column(Numeric(20, 4), nullable=False, comment='成交额（元）')
    adjustflag = Column(Integer, nullable=False, comment='复权状态（1：后复权，2：前复权，3：不复权）')
    turn = Column(Numeric(10, 6), comment='换手率')
    tradestatus = Column(Integer, nullable=False, comment='交易状态（1：正常交易，0：停牌）')
    pct_chg = Column(Numeric(10, 6), comment='涨跌幅（百分比）')
    is_st = Column(Integer, nullable=False, comment='是否ST股（1是，0否）')
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment='创建时间')
```

### 3.2 项目目录结构

```
qfin_data/
├── .trae/
│   └── documents/
│       └── qfin_data_implementation_plan.md
├── reference/
│   ├── A股K线数据.md
│   └── 证券基本资料.md
├── src/
│   ├── __init__.py
│   ├── config.py           # 配置文件
│   ├── database.py         # 数据库连接和初始化
│   ├── models.py           # 数据库模型定义
│   ├── baostock_api.py     # baostock API 调用
│   ├── tasks.py            # 定时任务定义
│   └── utils.py            # 工具函数
├── main.py                 # 主程序
├── pyproject.toml          # 项目依赖
├── uv.lock                 # 依赖锁文件
└── README.md               # 项目说明
```

### 3.3 技术选型

- **Python 版本**: >= 3.12
- **依赖库**:
  - baostock: 用于获取金融数据
  - pandas: 用于数据处理
  - sqlalchemy: 用于 PostgreSQL 数据库连接和 ORM
  - APScheduler: 用于定时任务管理
  - python-dotenv: 用于环境变量管理

## 4. 实现步骤

1. **配置项目依赖**:
   - 更新 pyproject.toml 文件，添加所需依赖
   - 运行 `uv install` 安装依赖

2. **设计并创建数据库表结构**:
   - 创建数据库连接配置
   - 实现数据库模型定义 (models.py)
   - 实现数据库表结构创建脚本 (database.py)
   - 运行脚本创建数据库表

3. **实现证券基本资料获取和更新功能**:
   - 实现从 baostock 获取证券基本资料的函数
   - 实现数据对比和更新逻辑
   - 测试功能是否正常

4. **实现 A 股 K 线数据获取和更新功能**:
   - 实现从 baostock 获取 K 线数据的函数
   - 实现获取上一次数据时间的逻辑
   - 实现数据存储功能
   - 测试功能是否正常

5. **配置定时任务**:
   - 配置 APScheduler
   - 设置证券基本资料更新任务（每周日晚10点）
   - 设置 A 股 K 线数据更新任务（每天凌晨1点）

6. **整合主程序**:
   - 实现主程序入口
   - 实现服务启动和停止功能
   - 测试整体功能

## 5. 风险评估

1. **数据获取失败**:
   - 风险: baostock API 可能会出现访问限制或故障
   - 应对: 实现错误处理和重试机制

2. **数据库连接问题**:
   - 风险: 数据库连接可能会断开或超时
   - 应对: 实现数据库连接池和重连机制

3. **数据量过大**:
   - 风险: A 股 K 线数据量较大，可能会导致存储和处理问题
   - 应对: 实现分批处理和索引优化

4. **定时任务执行失败**:
   - 风险: 定时任务可能会因为各种原因执行失败
   - 应对: 实现任务执行日志和监控机制

## 6. 测试计划

1. **单元测试**:
   - 测试数据库连接和初始化功能
   - 测试 baostock API 调用功能
   - 测试数据处理和存储功能

2. **集成测试**:
   - 测试定时任务配置和执行
   - 测试整体服务启动和运行

3. **性能测试**:
   - 测试数据获取和存储的性能
   - 测试服务在长时间运行下的稳定性

## 7. 部署计划

1. **本地开发环境**:
   - 安装 PostgreSQL 数据库
   - 配置环境变量
   - 运行服务

2. **生产环境**:
   - 部署 PostgreSQL 数据库
   - 配置环境变量
   - 部署服务并设置为系统服务
   - 配置监控和日志

## 8. 维护计划

1. **定期检查**:
   - 检查服务运行状态
   - 检查数据库存储空间
   - 检查日志文件

2. **数据备份**:
   - 定期备份数据库
   - 制定数据恢复计划

3. **更新维护**:
   - 定期更新依赖库
   - 定期检查 baostock API 变化
   - 优化代码和性能
