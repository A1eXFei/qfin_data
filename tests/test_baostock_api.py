import pytest
import pandas as pd
from src.baostock_api import BaostockAPI


def test_login(mock_baostock):
    """测试登录功能"""
    api = BaostockAPI()
    api.login()
    mock_baostock.login.assert_called_once()


def test_logout(mock_baostock):
    """测试登出功能"""
    api = BaostockAPI()
    api.login()
    api.logout()
    mock_baostock.logout.assert_called_once()


def test_get_stock_basic(mock_baostock):
    """测试获取证券基本资料"""
    # 模拟返回数据
    mock_bs_result = type('MockResult', (), {})()
    mock_bs_result.error_code = '0'
    mock_bs_result.error_msg = 'success'
    mock_bs_result.data = [
        ['code', 'code_name', 'ipoDate', 'outDate', 'type', 'status'],
        ['600000.SH', '浦发银行', '1999-11-10', '', '1', '1'],
        ['600001.SH', '邯郸钢铁', '1998-01-22', '2019-12-31', '1', '0']
    ]
    mock_bs_result.fields = mock_bs_result.data[0]
    
    # 模拟 next 方法，返回 True 两次，然后返回 False
    call_count = 0
    def mock_next():
        nonlocal call_count
        call_count += 1
        return call_count <= 2
    mock_bs_result.next = mock_next
    
    # 模拟 get_row_data 方法
    def mock_get_row_data():
        nonlocal call_count
        return mock_bs_result.data[call_count]
    mock_bs_result.get_row_data = mock_get_row_data
    
    mock_baostock.query_stock_basic.return_value = mock_bs_result
    
    api = BaostockAPI()
    result = api.get_stock_basic()
    
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert result.iloc[0]['code'] == '600000.SH'
    assert result.iloc[0]['code_name'] == '浦发银行'


def test_get_stock_k_data(mock_baostock):
    """测试获取 K 线数据"""
    # 模拟返回数据
    mock_bs_result = type('MockResult', (), {})()
    mock_bs_result.error_code = '0'
    mock_bs_result.error_msg = 'success'
    mock_bs_result.data = [
        ['date', 'code', 'open', 'high', 'low', 'close', 'preclose', 'volume', 'amount', 'adjustflag', 'turn', 'tradestatus', 'pctChg', 'isST'],
        ['2026-04-01', '600000.SH', '10.0', '10.5', '9.8', '10.2', '9.9', '1000000', '10200000', '3', '0.5', '1', '3.03', '0'],
        ['2026-04-02', '600000.SH', '10.2', '10.8', '10.0', '10.5', '10.2', '1200000', '12600000', '3', '0.6', '1', '2.94', '0']
    ]
    mock_bs_result.fields = mock_bs_result.data[0]
    
    # 模拟 next 方法，返回 True 两次，然后返回 False
    call_count = 0
    def mock_next():
        nonlocal call_count
        call_count += 1
        return call_count <= 2
    mock_bs_result.next = mock_next
    
    # 模拟 get_row_data 方法
    def mock_get_row_data():
        nonlocal call_count
        return mock_bs_result.data[call_count]
    mock_bs_result.get_row_data = mock_get_row_data
    
    mock_baostock.query_history_k_data_plus.return_value = mock_bs_result
    
    api = BaostockAPI()
    result = api.get_stock_k_data('600000.SH', '2026-04-01', '2026-04-02')
    
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert result.iloc[0]['code'] == '600000.SH'
    assert result.iloc[0]['date'] == '2026-04-01'


def test_get_stock_k_data_minute(mock_baostock):
    """测试获取分钟级 K 线数据"""
    # 模拟返回数据
    mock_bs_result = type('MockResult', (), {})()
    mock_bs_result.error_code = '0'
    mock_bs_result.error_msg = 'success'
    mock_bs_result.data = [
        ['date', 'time', 'code', 'open', 'high', 'low', 'close', 'volume', 'amount', 'adjustflag'],
        ['2026-04-02', '10:00:00', '600000.SH', '10.0', '10.2', '9.9', '10.1', '100000', '1010000', '3'],
        ['2026-04-02', '10:05:00', '600000.SH', '10.1', '10.3', '10.0', '10.2', '120000', '1224000', '3']
    ]
    mock_bs_result.fields = mock_bs_result.data[0]
    
    # 模拟 next 方法，返回 True 两次，然后返回 False
    call_count = 0
    def mock_next():
        nonlocal call_count
        call_count += 1
        return call_count <= 2
    mock_bs_result.next = mock_next
    
    # 模拟 get_row_data 方法
    def mock_get_row_data():
        nonlocal call_count
        return mock_bs_result.data[call_count]
    mock_bs_result.get_row_data = mock_get_row_data
    
    mock_baostock.query_history_k_data_plus.return_value = mock_bs_result
    
    api = BaostockAPI()
    result = api.get_stock_k_data('600000.SH', '2026-04-02', '2026-04-02', frequency='5')
    
    assert isinstance(result, pd.DataFrame)
    assert len(result) == 2
    assert result.iloc[0]['code'] == '600000.SH'
    assert result.iloc[0]['time'] == '10:00:00'


def test_get_stock_k_data_error(mock_baostock):
    """测试获取 K 线数据失败的情况"""
    # 模拟返回错误
    mock_bs_result = type('MockResult', (), {})()
    mock_bs_result.error_code = '1'
    mock_bs_result.error_msg = 'error'
    mock_baostock.query_history_k_data_plus.return_value = mock_bs_result
    
    api = BaostockAPI()
    result = api.get_stock_k_data('600000.SH', '2026-04-01', '2026-04-02')
    
    assert result is None