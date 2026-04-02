import logging
from logging.handlers import TimedRotatingFileHandler
from datetime import datetime
import os
import pandas as pd

from .config import LOG_CONFIG
from .database import SessionLocal
from .models import (
    StockKDataDailyRaw, 
    StockKDataDailyForward, 
    StockKDataDailyBackward, 
    StockKDataWeeklyRaw, 
    StockKDataWeeklyForward, 
    StockKDataWeeklyBackward, 
    StockKDataMonthlyRaw, 
    StockKDataMonthlyForward, 
    StockKDataMonthlyBackward, 
    StockKData5MinRaw, 
    StockKData5MinForward, 
    StockKData5MinBackward, 
    StockKData15MinRaw, 
    StockKData15MinForward, 
    StockKData15MinBackward, 
    StockKData30MinRaw, 
    StockKData30MinForward, 
    StockKData30MinBackward, 
    StockKData60MinRaw, 
    StockKData60MinForward, 
    StockKData60MinBackward
)

def setup_logger():
    """设置日志系统"""
    # 创建日志目录（如果不存在）
    log_dir = 'logs'
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # 生成今天的日志文件名
    today = datetime.now().strftime('%Y%m%d')
    log_file = LOG_CONFIG['file_pattern'].format(date=today)
    log_file_path = os.path.join(log_dir, log_file)
    
    # 创建 logger
    logger = logging.getLogger('qfin_data')
    logger.setLevel(LOG_CONFIG['level'])
    
    # 清除已有的 handlers
    if logger.handlers:
        logger.handlers.clear()
    
    # 创建文件 handler，每天凌晨轮换
    file_handler = TimedRotatingFileHandler(
        log_file_path,
        when='midnight',
        interval=1,
        backupCount=30,
        encoding='utf-8'
    )
    file_handler.setLevel(LOG_CONFIG['level'])
    
    # 创建 formatter
    formatter = logging.Formatter(LOG_CONFIG['format'])
    file_handler.setFormatter(formatter)
    
    # 添加 handler 到 logger
    logger.addHandler(file_handler)
    
    # 同时输出到控制台
    console_handler = logging.StreamHandler()
    console_handler.setLevel(LOG_CONFIG['level'])
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    return logger

# 创建全局 logger
logger = setup_logger()

# 确保 exports 目录存在
exports_dir = 'exports'
if not os.path.exists(exports_dir):
    os.makedirs(exports_dir)

def get_k_data_model(frequency, adjustflag):
    """根据频率和复权类型获取对应的 K 线数据模型"""
    # 复权类型映射：1-后复权，2-前复权，3-不复权
    adjust_map = {
        '1': 'Backward',  # 后复权
        '2': 'Forward',   # 前复权
        '3': 'Raw'        # 不复权
    }
    
    adjust_suffix = adjust_map.get(adjustflag, 'Raw')
    
    model_map = {
        'd': f'StockKDataDaily{adjust_suffix}',
        'w': f'StockKDataWeekly{adjust_suffix}',
        'm': f'StockKDataMonthly{adjust_suffix}',
        '5': f'StockKData5Min{adjust_suffix}',
        '15': f'StockKData15Min{adjust_suffix}',
        '30': f'StockKData30Min{adjust_suffix}',
        '60': f'StockKData60Min{adjust_suffix}'
    }
    
    model_name = model_map.get(frequency, f'StockKDataDaily{adjust_suffix}')
    return globals().get(model_name, StockKDataDailyRaw)

def export_k_data_to_csv(code, start_date, end_date, frequency, adjustflag):
    """
    导出 K 线数据到 CSV 文件
    
    参数:
    code: 证券代码
    start_date: 开始日期 (YYYY-MM-DD)
    end_date: 结束日期 (YYYY-MM-DD)
    frequency: K 线类型，d=日线、w=周线、m=月线、5=5分钟、15=15分钟、30=30分钟、60=60分钟
    adjustflag: 复权类型，1=后复权、2=前复权、3=不复权
    """
    logger.info(f"开始导出 {code} {frequency} K 线数据（复权类型：{adjustflag}）: {start_date} 到 {end_date}")
    
    # 获取对应的模型
    k_data_model = get_k_data_model(frequency, adjustflag)
    
    # 创建数据库会话
    db = SessionLocal()
    
    try:
        # 查询数据
        query = db.query(k_data_model).filter(
            k_data_model.code == code,
            k_data_model.date >= start_date,
            k_data_model.date <= end_date
        ).order_by(k_data_model.date)
        
        # 获取数据
        k_data = query.all()
        
        if not k_data:
            logger.warning(f"没有找到 {code} {frequency} K 线数据（复权类型：{adjustflag}）: {start_date} 到 {end_date}")
            return None
        
        # 转换为 DataFrame
        data = []
        for item in k_data:
            item_dict = {
                'date': item.date.strftime('%Y-%m-%d'),
                'code': item.code,
                'open': float(item.open) if item.open else 0.0,
                'high': float(item.high) if item.high else 0.0,
                'low': float(item.low) if item.low else 0.0,
                'close': float(item.close) if item.close else 0.0,
                'preclose': float(item.preclose) if item.preclose else 0.0,
                'volume': int(item.volume) if item.volume else 0,
                'amount': float(item.amount) if item.amount else 0.0,
                'turn': float(item.turn) if item.turn else None,
                'tradestatus': int(item.tradestatus) if item.tradestatus else 1,
                'pct_chg': float(item.pct_chg) if item.pct_chg else 0.0,
                'is_st': int(item.is_st) if item.is_st else 0
            }
            
            # 对于分钟级数据，添加时间字段
            if hasattr(item, 'time') and item.time:
                item_dict['time'] = item.time
            
            data.append(item_dict)
        
        df = pd.DataFrame(data)
        
        # 生成文件名
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
        filename = f"exports/{code}_{frequency}_adjust{adjustflag}_{start_date}_{end_date}_{timestamp}.csv"
        
        # 导出为 CSV
        df.to_csv(filename, index=False, encoding='utf-8-sig')
        
        logger.info(f"导出成功: {filename}")
        return filename
    except Exception as e:
        logger.error(f"导出 K 线数据失败: {e}")
        return None
    finally:
        db.close()
