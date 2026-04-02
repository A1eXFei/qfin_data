import pytest
import os
import sys
from unittest.mock import Mock, patch

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.database import init_db, SessionLocal
from src.models import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

@pytest.fixture(scope='session')
def test_db():
    """创建测试数据库"""
    # 使用内存数据库进行测试
    engine = create_engine('sqlite:///:memory:')
    Base.metadata.create_all(engine)
    
    # 创建会话
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = TestingSessionLocal()
    
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(engine)

@pytest.fixture(scope='function')
def mock_baostock():
    """模拟 baostock API"""
    with patch('src.baostock_api.bs') as mock_bs:
        # 模拟登录
        mock_bs.login.return_value.error_code = '0'
        mock_bs.login.return_value.error_msg = 'success'
        
        # 模拟登出
        mock_bs.logout.return_value.error_code = '0'
        mock_bs.logout.return_value.error_msg = 'success'
        
        yield mock_bs