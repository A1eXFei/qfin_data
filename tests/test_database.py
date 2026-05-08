import pytest
from unittest.mock import patch, MagicMock
from src.database import init_db, SessionLocal
from sqlalchemy import create_engine, text


def test_init_db():
    """测试数据库初始化"""
    init_db()
    assert True


def test_session_local():
    """测试数据库会话"""
    db = SessionLocal()
    assert db is not None
    db.close()


def test_database_connection():
    """测试数据库连接"""
    from src.config import DATABASE_URL
    engine = create_engine(DATABASE_URL)
    connection = engine.connect()
    assert connection is not None
    connection.close()


def test_tables_created():
    """测试表是否正确创建"""
    from src.config import DATABASE_URL
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        result = conn.execute(text(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'main'"
        )).fetchall()
        table_names = [t[0] for t in result]
        
        assert 'stock_basic' in table_names
        assert 'stock_k_data_daily_raw' in table_names
        assert 'stock_k_data_daily_forward' in table_names
        assert 'stock_k_data_daily_backward' in table_names


def test_stock_basic_table_schema():
    """测试 stock_basic 表结构"""
    from src.config import DATABASE_URL
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        result = conn.execute(text("PRAGMA table_info('stock_basic')")).fetchall()
        columns = {col[1]: col[2] for col in result}
        
        assert 'code' in columns
        assert 'code_name' in columns
        assert 'ipo_date' in columns
        assert 'type' in columns
        assert 'status' in columns


def test_k_data_table_no_primary_key():
    """测试 K 线数据表无主键约束"""
    from src.config import DATABASE_URL
    engine = create_engine(DATABASE_URL)
    
    with engine.connect() as conn:
        result = conn.execute(text("PRAGMA table_info('stock_k_data_daily_raw')")).fetchall()
        pk_columns = [col for col in result if col[5] == 1]
        
        assert len(pk_columns) == 0, "K 线数据表应该没有主键约束"
