import pytest
import os
from datetime import date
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
    # 测试日线数据模型
    assert get_k_data_model('d', '3') == StockKDataDailyRaw
    assert get_k_data_model('d', '2') == StockKDataDailyForward
    assert get_k_data_model('d', '1') == StockKDataDailyBackward
    
    # 测试周线数据模型
    assert get_k_data_model('w', '3') == StockKDataWeeklyRaw
    
    # 测试月线数据模型
    assert get_k_data_model('m', '3') == StockKDataMonthlyRaw
    
    # 测试分钟级数据模型
    assert get_k_data_model('5', '3') == StockKData5MinRaw


def test_setup_logger():
    """测试设置日志系统"""
    logger = setup_logger()
    assert logger is not None
    assert logger.name == 'qfin_data'


def test_export_k_data_to_csv(test_db):
    """测试导出 K 线数据到 CSV 文件"""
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
    test_db.add(k_data)
    test_db.commit()
    
    # 导出数据
    result = export_k_data_to_csv(
        code='600000.SH',
        start_date='2026-04-01',
        end_date='2026-04-01',
        frequency='d',
        adjustflag='3'
    )
    
    # 验证导出成功
    assert result is not None
    assert os.path.exists(result)
    
    # 清理测试文件
    if os.path.exists(result):
        os.remove(result)


def test_export_k_data_to_csv_no_data(test_db):
    """测试导出不存在的 K 线数据"""
    # 导出不存在的数据
    result = export_k_data_to_csv(
        code='600000.SH',
        start_date='2026-04-01',
        end_date='2026-04-01',
        frequency='d',
        adjustflag='3'
    )
    
    # 验证导出失败
    assert result is None
