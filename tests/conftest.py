import pytest
import os
import sys
import tempfile
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.database import init_db, SessionLocal, engine
from src.models import Base
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker


@pytest.fixture(scope='session')
def test_db():
    """创建测试数据库"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, 'test.duckdb')
        test_engine = create_engine(f"duckdb:///{db_path}")
        
        with test_engine.connect() as conn:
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
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS stock_k_data_daily_raw (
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
            """))
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS stock_k_data_daily_forward (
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
            """))
            conn.execute(text("""
                CREATE TABLE IF NOT EXISTS stock_k_data_daily_backward (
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
            """))
            conn.commit()
        
        TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        db = TestingSessionLocal()
        
        try:
            yield db
        finally:
            db.close()


@pytest.fixture(scope='function')
def mock_baostock():
    """模拟 baostock API"""
    with patch('src.baostock_api.bs') as mock_bs:
        mock_bs.login.return_value.error_code = '0'
        mock_bs.login.return_value.error_msg = 'success'
        mock_bs.logout.return_value.error_code = '0'
        mock_bs.logout.return_value.error_msg = 'success'
        yield mock_bs
