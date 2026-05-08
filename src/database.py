import os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError

from .config import DATABASE_URL, DUCKDB_PATH
from .models import Base


def ensure_data_directory():
    """确保数据目录存在"""
    db_dir = os.path.dirname(DUCKDB_PATH)
    if db_dir and not os.path.exists(db_dir):
        os.makedirs(db_dir, exist_ok=True)


ensure_data_directory()

engine = create_engine(
    DATABASE_URL,
    connect_args={"read_only": False},
    pool_pre_ping=True,
    echo=False
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库和表结构"""
    from .utils import logger

    try:
        with engine.connect() as conn:
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS stock_basic (
                    code VARCHAR(10) PRIMARY KEY,
                    code_name VARCHAR(50) NOT NULL,
                    ipo_date DATE,
                    out_date DATE,
                    type INTEGER NOT NULL,
                    status INTEGER NOT NULL,
                    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
                )
            """))
            
            _create_k_data_tables(conn)
            
            conn.commit()
        logger.info("DuckDB 数据库表结构初始化成功")
    except SQLAlchemyError as e:
        logger.error(f"数据库表结构初始化失败: {e}")
        raise


def _create_k_data_tables(conn):
    """创建 K 线数据表"""
    
    base_create_sql = """
        CREATE TABLE IF NOT EXISTS {table_name} (
            id BIGINT,
            date DATE NOT NULL,
            code VARCHAR(10) NOT NULL,
            open DECIMAL(10, 4) NOT NULL,
            high DECIMAL(10, 4) NOT NULL,
            low DECIMAL(10, 4) NOT NULL,
            close DECIMAL(10, 4) NOT NULL,
            preclose DECIMAL(10, 4),
            volume BIGINT NOT NULL,
            amount DECIMAL(20, 4) NOT NULL,
            turn DECIMAL(10, 6),
            tradestatus INTEGER NOT NULL,
            pct_chg DECIMAL(10, 6),
            is_st INTEGER NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
        )
    """
    
    minute_create_sql = """
        CREATE TABLE IF NOT EXISTS {table_name} (
            id BIGINT,
            date DATE NOT NULL,
            code VARCHAR(10) NOT NULL,
            open DECIMAL(10, 4) NOT NULL,
            high DECIMAL(10, 4) NOT NULL,
            low DECIMAL(10, 4) NOT NULL,
            close DECIMAL(10, 4) NOT NULL,
            preclose DECIMAL(10, 4),
            volume BIGINT NOT NULL,
            amount DECIMAL(20, 4) NOT NULL,
            turn DECIMAL(10, 6),
            tradestatus INTEGER NOT NULL,
            pct_chg DECIMAL(10, 6),
            is_st INTEGER NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
            time VARCHAR(15)
        )
    """
    
    tables = [
        'stock_k_data_daily_raw',
        'stock_k_data_daily_forward',
        'stock_k_data_daily_backward',
        'stock_k_data_weekly_raw',
        'stock_k_data_weekly_forward',
        'stock_k_data_weekly_backward',
        'stock_k_data_monthly_raw',
        'stock_k_data_monthly_forward',
        'stock_k_data_monthly_backward',
    ]
    
    minute_tables = [
        'stock_k_data_5min_raw',
        'stock_k_data_5min_forward',
        'stock_k_data_5min_backward',
        'stock_k_data_15min_raw',
        'stock_k_data_15min_forward',
        'stock_k_data_15min_backward',
        'stock_k_data_30min_raw',
        'stock_k_data_30min_forward',
        'stock_k_data_30min_backward',
        'stock_k_data_60min_raw',
        'stock_k_data_60min_forward',
        'stock_k_data_60min_backward',
    ]
    
    for table in tables:
        conn.execute(text(base_create_sql.format(table_name=table)))
    
    for table in minute_tables:
        conn.execute(text(minute_create_sql.format(table_name=table)))
