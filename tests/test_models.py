import pytest
from datetime import date
from src.models import StockBasic, StockKDataDailyRaw, StockKDataDailyForward, StockKDataDailyBackward


def test_stock_basic_model(test_db):
    """测试证券基本资料模型"""
    # 创建测试数据
    stock = StockBasic(
        code='600000.SH',
        code_name='浦发银行',
        ipo_date=date(1999, 11, 10),
        type=1,
        status=1
    )
    
    # 添加到数据库
    test_db.add(stock)
    test_db.commit()
    
    # 从数据库查询
    result = test_db.query(StockBasic).filter(StockBasic.code == '600000.SH').first()
    
    # 验证数据
    assert result is not None
    assert result.code == '600000.SH'
    assert result.code_name == '浦发银行'
    assert result.ipo_date == date(1999, 11, 10)
    assert result.type == 1
    assert result.status == 1


def test_stock_k_data_model(test_db):
    """测试 K 线数据模型"""
    # 创建测试数据
    k_data = StockKDataDailyRaw(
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
    
    # 添加到数据库
    test_db.add(k_data)
    test_db.commit()
    
    # 从数据库查询
    result = test_db.query(StockKDataDailyRaw).filter(
        StockKDataDailyRaw.code == '600000.SH',
        StockKDataDailyRaw.date == date(2026, 4, 1)
    ).first()
    
    # 验证数据
    assert result is not None
    assert result.code == '600000.SH'
    assert result.date == date(2026, 4, 1)
    assert result.open == 10.0
    assert result.high == 10.5
    assert result.low == 9.8
    assert result.close == 10.2
    assert result.volume == 1000000
    assert result.amount == 10200000


def test_stock_k_data_forward_model(test_db):
    """测试前复权 K 线数据模型"""
    # 创建测试数据
    k_data = StockKDataDailyForward(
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
    
    # 添加到数据库
    test_db.add(k_data)
    test_db.commit()
    
    # 从数据库查询
    result = test_db.query(StockKDataDailyForward).filter(
        StockKDataDailyForward.code == '600000.SH',
        StockKDataDailyForward.date == date(2026, 4, 1)
    ).first()
    
    # 验证数据
    assert result is not None
    assert result.code == '600000.SH'
    assert result.date == date(2026, 4, 1)


def test_stock_k_data_backward_model(test_db):
    """测试后复权 K 线数据模型"""
    # 创建测试数据
    k_data = StockKDataDailyBackward(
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
    
    # 添加到数据库
    test_db.add(k_data)
    test_db.commit()
    
    # 从数据库查询
    result = test_db.query(StockKDataDailyBackward).filter(
        StockKDataDailyBackward.code == '600000.SH',
        StockKDataDailyBackward.date == date(2026, 4, 1)
    ).first()
    
    # 验证数据
    assert result is not None
    assert result.code == '600000.SH'
    assert result.date == date(2026, 4, 1)
