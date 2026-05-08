import pytest
import os
import tempfile
from datetime import date
from unittest.mock import patch
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from src.utils import (
    get_k_data_model, 
    export_k_data_to_csv,
    setup_logger
)
from src.models import (
    StockKDataDailyRaw, 
    StockKDataDailyForward, 
    StockKDataDailyBackward,
    StockKDataWeeklyRaw,
    StockKDataMonthlyRaw,
    StockKData5MinRaw
)


def test_get_k_data_model():
    """测试获取 K 线数据模型"""
    assert get_k_data_model('d', '3') == StockKDataDailyRaw
    assert get_k_data_model('d', '2') == StockKDataDailyForward
    assert get_k_data_model('d', '1') == StockKDataDailyBackward
    assert get_k_data_model('w', '3') == StockKDataWeeklyRaw
    assert get_k_data_model('m', '3') == StockKDataMonthlyRaw
    assert get_k_data_model('5', '3') == StockKData5MinRaw


def test_setup_logger():
    """测试设置日志系统"""
    logger = setup_logger()
    assert logger is not None
    assert logger.name == 'qfin_data'


def test_export_k_data_to_csv():
    """测试导出 K 线数据到 CSV 文件"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, 'test.duckdb')
        test_engine = create_engine(f"duckdb:///{db_path}")
        
        with test_engine.connect() as conn:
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
            conn.commit()
        
        TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        test_db = TestSession()
        
        k_data = StockKDataDailyRaw(
            id=1,
            date=date(2026, 4, 1),
            code='600000.SH',
            open=10.0,
            high=10.5,
            low=9.8,
            close=10.2,
            volume=1000000,
            amount=10200000,
            tradestatus=1,
            is_st=0
        )
        test_db.add(k_data)
        test_db.commit()
        
        with patch('src.utils.SessionLocal') as mock_session:
            mock_session.return_value = test_db
            
            result = export_k_data_to_csv(
                code='600000.SH',
                start_date='2026-04-01',
                end_date='2026-04-01',
                frequency='d',
                adjustflag='3'
            )
            
            assert result is not None
            assert os.path.exists(result)
            
            if os.path.exists(result):
                os.remove(result)
        
        test_db.close()


def test_export_k_data_to_csv_no_data():
    """测试导出不存在的 K 线数据"""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = os.path.join(tmpdir, 'test.duckdb')
        test_engine = create_engine(f"duckdb:///{db_path}")
        
        with test_engine.connect() as conn:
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
            conn.commit()
        
        TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        test_db = TestSession()
        
        with patch('src.utils.SessionLocal') as mock_session:
            mock_session.return_value = test_db
            
            result = export_k_data_to_csv(
                code='600000.SH',
                start_date='2026-04-01',
                end_date='2026-04-01',
                frequency='d',
                adjustflag='3'
            )
            
            assert result is None
        
        test_db.close()
