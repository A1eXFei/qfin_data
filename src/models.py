from sqlalchemy import Column, String, Integer, Date, DateTime, Numeric, BigInteger
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class StockBasic(Base):
    """证券基本资料表"""
    __tablename__ = 'stock_basic'
    
    code = Column(String(10), primary_key=True, comment='证券代码')
    code_name = Column(String(50), nullable=False, comment='证券名称')
    ipo_date = Column(Date, comment='上市日期')
    out_date = Column(Date, comment='退市日期')
    type = Column(Integer, nullable=False, comment='证券类型（1：股票，2：指数，3：其它，4：可转债，5：ETF）')
    status = Column(Integer, nullable=False, comment='上市状态（1：上市，0：退市）')
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), comment='更新时间')

class StockKData(Base):
    """K线数据基类"""
    __abstract__ = True
    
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
    turn = Column(Numeric(10, 6), comment='换手率')
    tradestatus = Column(Integer, nullable=False, comment='交易状态（1：正常交易，0：停牌）')
    pct_chg = Column(Numeric(10, 6), comment='涨跌幅（百分比）')
    is_st = Column(Integer, nullable=False, comment='是否ST股（1是，0否）')
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment='创建时间')

# 日线数据 - 不同复权类型
class StockKDataDailyRaw(StockKData):
    """A股日线数据表 - 不复权"""
    __tablename__ = 'stock_k_data_daily_raw'

class StockKDataDailyForward(StockKData):
    """A股日线数据表 - 前复权"""
    __tablename__ = 'stock_k_data_daily_forward'

class StockKDataDailyBackward(StockKData):
    """A股日线数据表 - 后复权"""
    __tablename__ = 'stock_k_data_daily_backward'

# 周线数据 - 不同复权类型
class StockKDataWeeklyRaw(StockKData):
    """A股周线数据表 - 不复权"""
    __tablename__ = 'stock_k_data_weekly_raw'

class StockKDataWeeklyForward(StockKData):
    """A股周线数据表 - 前复权"""
    __tablename__ = 'stock_k_data_weekly_forward'

class StockKDataWeeklyBackward(StockKData):
    """A股周线数据表 - 后复权"""
    __tablename__ = 'stock_k_data_weekly_backward'

# 月线数据 - 不同复权类型
class StockKDataMonthlyRaw(StockKData):
    """A股月线数据表 - 不复权"""
    __tablename__ = 'stock_k_data_monthly_raw'

class StockKDataMonthlyForward(StockKData):
    """A股月线数据表 - 前复权"""
    __tablename__ = 'stock_k_data_monthly_forward'

class StockKDataMonthlyBackward(StockKData):
    """A股月线数据表 - 后复权"""
    __tablename__ = 'stock_k_data_monthly_backward'

# 5分钟K线数据 - 不同复权类型
class StockKData5MinRaw(StockKData):
    """A股5分钟K线数据表 - 不复权"""
    __tablename__ = 'stock_k_data_5min_raw'
    time = Column(String(15), comment='交易所行情时间')

class StockKData5MinForward(StockKData):
    """A股5分钟K线数据表 - 前复权"""
    __tablename__ = 'stock_k_data_5min_forward'
    time = Column(String(15), comment='交易所行情时间')

class StockKData5MinBackward(StockKData):
    """A股5分钟K线数据表 - 后复权"""
    __tablename__ = 'stock_k_data_5min_backward'
    time = Column(String(15), comment='交易所行情时间')

# 15分钟K线数据 - 不同复权类型
class StockKData15MinRaw(StockKData):
    """A股15分钟K线数据表 - 不复权"""
    __tablename__ = 'stock_k_data_15min_raw'
    time = Column(String(15), comment='交易所行情时间')

class StockKData15MinForward(StockKData):
    """A股15分钟K线数据表 - 前复权"""
    __tablename__ = 'stock_k_data_15min_forward'
    time = Column(String(15), comment='交易所行情时间')

class StockKData15MinBackward(StockKData):
    """A股15分钟K线数据表 - 后复权"""
    __tablename__ = 'stock_k_data_15min_backward'
    time = Column(String(15), comment='交易所行情时间')

# 30分钟K线数据 - 不同复权类型
class StockKData30MinRaw(StockKData):
    """A股30分钟K线数据表 - 不复权"""
    __tablename__ = 'stock_k_data_30min_raw'
    time = Column(String(15), comment='交易所行情时间')

class StockKData30MinForward(StockKData):
    """A股30分钟K线数据表 - 前复权"""
    __tablename__ = 'stock_k_data_30min_forward'
    time = Column(String(15), comment='交易所行情时间')

class StockKData30MinBackward(StockKData):
    """A股30分钟K线数据表 - 后复权"""
    __tablename__ = 'stock_k_data_30min_backward'
    time = Column(String(15), comment='交易所行情时间')

# 60分钟K线数据 - 不同复权类型
class StockKData60MinRaw(StockKData):
    """A股60分钟K线数据表 - 不复权"""
    __tablename__ = 'stock_k_data_60min_raw'
    time = Column(String(15), comment='交易所行情时间')

class StockKData60MinForward(StockKData):
    """A股60分钟K线数据表 - 前复权"""
    __tablename__ = 'stock_k_data_60min_forward'
    time = Column(String(15), comment='交易所行情时间')

class StockKData60MinBackward(StockKData):
    """A股60分钟K线数据表 - 后复权"""
    __tablename__ = 'stock_k_data_60min_backward'
    time = Column(String(15), comment='交易所行情时间')
