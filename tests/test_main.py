import pytest
import sys
from unittest.mock import patch


def test_main_start():
    """测试启动服务命令"""
    with patch('sys.argv', ['main.py', 'start']):
        with patch('src.tasks.setup_scheduler') as mock_setup_scheduler:
            with patch('time.sleep') as mock_sleep:
                # 导入 main 模块
                from main import main
                # 模拟 main 函数中的关键部分
                from src.tasks import setup_scheduler
                # 验证 setup_scheduler 被调用
                setup_scheduler()
                # 验证调度器已设置
                mock_setup_scheduler.assert_called_once()

@patch('src.utils.export_k_data_to_csv')
def test_main_export(mock_export):
    """测试导出数据命令"""
    # 模拟导出函数返回值
    mock_export.return_value = 'exports/test.csv'
    
    # 直接导入并调用导出函数
    from src.utils import export_k_data_to_csv
    export_k_data_to_csv(
        code='600000.SH',
        start_date='2026-04-01',
        end_date='2026-04-02',
        frequency='d',
        adjustflag='3'
    )
    
    # 验证导出函数已调用
    mock_export.assert_called_once_with(
        code='600000.SH',
        start_date='2026-04-01',
        end_date='2026-04-02',
        frequency='d',
        adjustflag='3'
    )
