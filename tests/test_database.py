import pytest
from unittest.mock import patch, MagicMock
from src.database import init_db, SessionLocal, create_database_if_not_exists
from src.models import Base
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError


def test_init_db():
    """测试数据库初始化"""
    # 测试数据库初始化功能
    init_db()
    # 初始化应该不会抛出异常
    assert True


def test_session_local():
    """测试数据库会话"""
    # 测试创建数据库会话
    db = SessionLocal()
    assert db is not None
    db.close()


def test_database_connection():
    """测试数据库连接"""
    # 测试数据库连接是否正常
    from src.config import DATABASE_URL
    engine = create_engine(DATABASE_URL)
    connection = engine.connect()
    assert connection is not None
    connection.close()

@patch('src.database.create_engine')
def test_create_database_if_not_exists(mock_create_engine):
    """测试创建数据库功能"""
    # 模拟连接对象
    mock_conn = MagicMock()
    mock_result = MagicMock()
    mock_result.fetchone.return_value = None  # 数据库不存在
    mock_conn.execute.side_effect = [mock_result, None]  # 先检查，然后创建
    
    # 模拟引擎
    mock_engine = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = mock_conn
    mock_create_engine.return_value = mock_engine
    
    # 执行创建数据库函数
    create_database_if_not_exists()
    
    # 验证函数被调用
    mock_create_engine.assert_called()
    mock_conn.execute.assert_called()

@patch('src.database.create_engine')
def test_create_database_if_exists(mock_create_engine):
    """测试数据库已存在的情况"""
    # 模拟连接对象
    mock_conn = MagicMock()
    mock_result = MagicMock()
    mock_result.fetchone.return_value = (1,)  # 数据库已存在
    mock_conn.execute.return_value = mock_result
    
    # 模拟引擎
    mock_engine = MagicMock()
    mock_engine.connect.return_value.__enter__.return_value = mock_conn
    mock_create_engine.return_value = mock_engine
    
    # 执行创建数据库函数
    create_database_if_not_exists()
    
    # 验证函数被调用
    mock_create_engine.assert_called()
    mock_conn.execute.assert_called_once()

@patch('src.database.create_database_if_not_exists')
def test_init_db_with_database_not_exists(mock_create_database):
    """测试数据库不存在时的初始化"""
    # 模拟 OperationalError 异常
    from src.database import engine
    original_connect = engine.connect
    
    # 第一次调用抛出异常，第二次调用成功
    call_count = 0
    
    def mock_connect():
        nonlocal call_count
        call_count += 1
        if call_count == 1:
            raise OperationalError("database does not exist", None, None)
        else:
            # 第二次调用返回一个模拟的连接对象
            mock_conn = MagicMock()
            mock_conn.close = MagicMock()
            return mock_conn
    
    engine.connect = mock_connect
    
    try:
        # 执行初始化
        init_db()
        # 验证创建数据库函数被调用
        mock_create_database.assert_called_once()
        # 验证 connect 方法被调用了两次
        assert call_count == 2
    finally:
        # 恢复原始连接方法
        engine.connect = original_connect
