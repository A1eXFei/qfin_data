import pytest
import pandas as pd
from datetime import date, datetime, timedelta
from unittest.mock import patch, MagicMock
from src.tasks import (
    update_stock_basic, 
    update_stock_k_data, 
    process_stock_k_data,
    reset_api_request_count,
    increment_api_request_count,
    is_api_request_limit_exceeded
)
from src.models import StockBasic


def test_reset_api_request_count():
    """测试重置 API 请求计数器"""
    increment_api_request_count()
    increment_api_request_count()
    reset_api_request_count()
    assert is_api_request_limit_exceeded() is False


def test_increment_api_request_count():
    """测试增加 API 请求计数器"""
    reset_api_request_count()
    increment_api_request_count()
    assert is_api_request_limit_exceeded() is False


def test_is_api_request_limit_exceeded():
    """测试 API 请求限制检查"""
    reset_api_request_count()
    assert is_api_request_limit_exceeded() is False


@patch('src.tasks.SessionLocal')
@patch('src.tasks.BaostockAPI')
def test_update_stock_basic(mock_baostock_api, mock_session_local):
    """测试更新证券基本资料"""
    import tempfile
    import os
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker
    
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
            conn.commit()
        
        TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        test_db = TestSession()
        mock_session_local.return_value = test_db
        
        mock_api_instance = MagicMock()
        mock_baostock_api.return_value = mock_api_instance
        
        mock_data = pd.DataFrame({
            'code': ['600000.SH', '600001.SH'],
            'code_name': ['浦发银行', '邯郸钢铁'],
            'ipoDate': ['1999-11-10', '1998-01-22'],
            'outDate': ['', '2019-12-31'],
            'type': ['1', '1'],
            'status': ['1', '0']
        })
        mock_api_instance.get_stock_basic.return_value = mock_data
        
        update_stock_basic()
        
        stocks = test_db.query(StockBasic).all()
        assert len(stocks) == 2
        assert stocks[0].code == '600000.SH'
        assert stocks[1].code == '600001.SH'
        test_db.close()


@patch('src.tasks.SessionLocal')
@patch('src.tasks.BaostockAPI')
def test_process_stock_k_data(mock_baostock_api, mock_session_local):
    """测试处理单个股票的 K 线数据"""
    import tempfile
    import os
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker
    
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
            conn.commit()
        
        TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        test_db = TestSession()
        mock_session_local.return_value = test_db
        
        stock = StockBasic(
            code='600000.SH',
            code_name='浦发银行',
            ipo_date=date(1999, 11, 10),
            type=1,
            status=1
        )
        test_db.add(stock)
        test_db.commit()
        
        mock_api_instance = MagicMock()
        mock_baostock_api.return_value = mock_api_instance
        
        mock_data = pd.DataFrame({
            'date': ['2026-04-01', '2026-04-02'],
            'code': ['600000.SH', '600000.SH'],
            'open': ['10.0', '10.2'],
            'high': ['10.5', '10.8'],
            'low': ['9.8', '10.0'],
            'close': ['10.2', '10.5'],
            'preclose': ['9.9', '10.2'],
            'volume': ['1000000', '1200000'],
            'amount': ['10200000', '12600000'],
            'adjustflag': ['3', '3'],
            'turn': ['0.5', '0.6'],
            'tradestatus': ['1', '1'],
            'pctChg': ['3.03', '2.94'],
            'isST': ['0', '0']
        })
        mock_api_instance.get_stock_k_data.return_value = mock_data
        
        result = process_stock_k_data(stock, frequency='d')
        
        assert len(result) == 2
        assert result[0]['code'] == '600000.SH'
        assert result[0]['date'] == date(2026, 4, 1)
        test_db.close()


@patch('src.tasks.SessionLocal')
@patch('src.tasks.BaostockAPI')
def test_update_stock_k_data(mock_baostock_api, mock_session_local):
    """测试更新 A 股 K 线数据"""
    import tempfile
    import os
    from sqlalchemy import create_engine, text
    from sqlalchemy.orm import sessionmaker
    from src.models import StockKDataDailyRaw
    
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
            conn.commit()
        
        TestSession = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)
        test_db = TestSession()
        mock_session_local.return_value = test_db
        
        stock = StockBasic(
            code='600000.SH',
            code_name='浦发银行',
            ipo_date=date(1999, 11, 10),
            type=1,
            status=1
        )
        test_db.add(stock)
        test_db.commit()
        
        mock_api_instance = MagicMock()
        mock_baostock_api.return_value = mock_api_instance
        
        mock_data = pd.DataFrame({
            'date': ['2026-04-01'],
            'code': ['600000.SH'],
            'open': ['10.0'],
            'high': ['10.5'],
            'low': ['9.8'],
            'close': ['10.2'],
            'preclose': ['9.9'],
            'volume': ['1000000'],
            'amount': ['10200000'],
            'adjustflag': ['3'],
            'turn': ['0.5'],
            'tradestatus': ['1'],
            'pctChg': ['3.03'],
            'isST': ['0']
        })
        mock_api_instance.get_stock_k_data.return_value = mock_data
        
        update_stock_k_data(frequency='d')
        
        k_data = test_db.query(StockKDataDailyRaw).filter(
            StockKDataDailyRaw.code == '600000.SH'
        ).all()
        assert len(k_data) == 1
        test_db.close()
