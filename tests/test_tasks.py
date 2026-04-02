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
    # 先增加计数器
    increment_api_request_count()
    increment_api_request_count()
    
    # 重置计数器
    reset_api_request_count()
    
    # 验证计数器已重置
    assert is_api_request_limit_exceeded() is False


def test_increment_api_request_count():
    """测试增加 API 请求计数器"""
    # 重置计数器
    reset_api_request_count()
    
    # 增加计数器
    increment_api_request_count()
    
    # 验证计数器已增加
    assert is_api_request_limit_exceeded() is False


def test_is_api_request_limit_exceeded():
    """测试 API 请求限制检查"""
    # 重置计数器
    reset_api_request_count()
    
    # 验证未超限
    assert is_api_request_limit_exceeded() is False


def test_update_stock_basic(mock_baostock, test_db):
    """测试更新证券基本资料"""
    # 模拟返回数据
    mock_bs_result = type('MockResult', (), {})()
    mock_bs_result.error_code = '0'
    mock_bs_result.error_msg = 'success'
    mock_bs_result.data = [
        ['code', 'code_name', 'ipoDate', 'outDate', 'type', 'status'],
        ['600000.SH', '浦发银行', '1999-11-10', '', '1', '1'],
        ['600001.SH', '邯郸钢铁', '1998-01-22', '2019-12-31', '1', '0']
    ]
    mock_baostock.query_stock_basic.return_value = mock_bs_result
    
    # 执行更新
    update_stock_basic()
    
    # 验证数据已添加到数据库
    stocks = test_db.query(StockBasic).all()
    assert len(stocks) == 2
    assert stocks[0].code == '600000.SH'
    assert stocks[1].code == '600001.SH'

@patch('src.tasks.BaostockAPI')
def test_process_stock_k_data(mock_baostock_api, test_db):
    """测试处理单个股票的 K 线数据"""
    # 创建测试股票
    stock = StockBasic(
        code='600000.SH',
        code_name='浦发银行',
        ipo_date=date(1999, 11, 10),
        type=1,
        status=1
    )
    test_db.add(stock)
    test_db.commit()
    
    # 模拟 API 返回数据
    mock_api_instance = MagicMock()
    mock_baostock_api.return_value = mock_api_instance
    
    # 创建模拟数据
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
    
    # 执行处理
    result = process_stock_k_data(stock, frequency='d')
    
    # 验证结果
    assert len(result) == 2
    assert result[0]['code'] == '600000.SH'
    assert result[0]['date'] == date(2026, 4, 1)

@patch('src.tasks.BaostockAPI')
def test_update_stock_k_data(mock_baostock_api, test_db):
    """测试更新 A 股 K 线数据"""
    # 创建测试股票
    stock = StockBasic(
        code='600000.SH',
        code_name='浦发银行',
        ipo_date=date(1999, 11, 10),
        type=1,
        status=1
    )
    test_db.add(stock)
    test_db.commit()
    
    # 模拟 API 返回数据
    mock_api_instance = MagicMock()
    mock_baostock_api.return_value = mock_api_instance
    
    # 创建模拟数据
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
    
    # 执行更新
    update_stock_k_data(frequency='d')
    
    # 验证数据已添加到数据库
    from src.models import StockKDataDailyRaw
    k_data = test_db.query(StockKDataDailyRaw).filter(
        StockKDataDailyRaw.code == '600000.SH'
    ).all()
    assert len(k_data) == 1
