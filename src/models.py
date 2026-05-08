from sqlalchemy import Column, String, Integer, Date, DateTime, Numeric, BigInteger
from sqlalchemy.sql import func
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class StockBasic(Base):
    __tablename__ = 'stock_basic'
    
    code = Column(String(10), primary_key=True)
    code_name = Column(String(50), nullable=False)
    ipo_date = Column(Date)
    out_date = Column(Date)
    type = Column(Integer, nullable=False)
    status = Column(Integer, nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())


class StockKData(Base):
    __abstract__ = True
    
    id = Column(BigInteger, primary_key=True)
    date = Column(Date, nullable=False)
    code = Column(String(10), nullable=False)
    open = Column(Numeric(10, 4), nullable=False)
    high = Column(Numeric(10, 4), nullable=False)
    low = Column(Numeric(10, 4), nullable=False)
    close = Column(Numeric(10, 4), nullable=False)
    preclose = Column(Numeric(10, 4))
    volume = Column(BigInteger, nullable=False)
    amount = Column(Numeric(20, 4), nullable=False)
    turn = Column(Numeric(10, 6))
    tradestatus = Column(Integer, nullable=False)
    pct_chg = Column(Numeric(10, 6))
    is_st = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class StockKDataDailyRaw(StockKData):
    __tablename__ = 'stock_k_data_daily_raw'


class StockKDataDailyForward(StockKData):
    __tablename__ = 'stock_k_data_daily_forward'


class StockKDataDailyBackward(StockKData):
    __tablename__ = 'stock_k_data_daily_backward'


class StockKDataWeeklyRaw(StockKData):
    __tablename__ = 'stock_k_data_weekly_raw'


class StockKDataWeeklyForward(StockKData):
    __tablename__ = 'stock_k_data_weekly_forward'


class StockKDataWeeklyBackward(StockKData):
    __tablename__ = 'stock_k_data_weekly_backward'


class StockKDataMonthlyRaw(StockKData):
    __tablename__ = 'stock_k_data_monthly_raw'


class StockKDataMonthlyForward(StockKData):
    __tablename__ = 'stock_k_data_monthly_forward'


class StockKDataMonthlyBackward(StockKData):
    __tablename__ = 'stock_k_data_monthly_backward'


class StockKData5MinRaw(StockKData):
    __tablename__ = 'stock_k_data_5min_raw'
    time = Column(String(15))


class StockKData5MinForward(StockKData):
    __tablename__ = 'stock_k_data_5min_forward'
    time = Column(String(15))


class StockKData5MinBackward(StockKData):
    __tablename__ = 'stock_k_data_5min_backward'
    time = Column(String(15))


class StockKData15MinRaw(StockKData):
    __tablename__ = 'stock_k_data_15min_raw'
    time = Column(String(15))


class StockKData15MinForward(StockKData):
    __tablename__ = 'stock_k_data_15min_forward'
    time = Column(String(15))


class StockKData15MinBackward(StockKData):
    __tablename__ = 'stock_k_data_15min_backward'
    time = Column(String(15))


class StockKData30MinRaw(StockKData):
    __tablename__ = 'stock_k_data_30min_raw'
    time = Column(String(15))


class StockKData30MinForward(StockKData):
    __tablename__ = 'stock_k_data_30min_forward'
    time = Column(String(15))


class StockKData30MinBackward(StockKData):
    __tablename__ = 'stock_k_data_30min_backward'
    time = Column(String(15))


class StockKData60MinRaw(StockKData):
    __tablename__ = 'stock_k_data_60min_raw'
    time = Column(String(15))


class StockKData60MinForward(StockKData):
    __tablename__ = 'stock_k_data_60min_forward'
    time = Column(String(15))


class StockKData60MinBackward(StockKData):
    __tablename__ = 'stock_k_data_60min_backward'
    time = Column(String(15))
