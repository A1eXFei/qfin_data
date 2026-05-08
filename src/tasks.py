from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

from .baostock_api import BaostockAPI
from .models import (
    StockBasic, 
    # 日线数据
    StockKDataDailyRaw, 
    StockKDataDailyForward, 
    StockKDataDailyBackward, 
    # 周线数据
    StockKDataWeeklyRaw, 
    StockKDataWeeklyForward, 
    StockKDataWeeklyBackward, 
    # 月线数据
    StockKDataMonthlyRaw, 
    StockKDataMonthlyForward, 
    StockKDataMonthlyBackward, 
    # 5分钟K线数据
    StockKData5MinRaw, 
    StockKData5MinForward, 
    StockKData5MinBackward, 
    # 15分钟K线数据
    StockKData15MinRaw, 
    StockKData15MinForward, 
    StockKData15MinBackward, 
    # 30分钟K线数据
    StockKData30MinRaw, 
    StockKData30MinForward, 
    StockKData30MinBackward, 
    # 60分钟K线数据
    StockKData60MinRaw, 
    StockKData60MinForward, 
    StockKData60MinBackward
)
from .database import SessionLocal
from .config import SCHEDULER_CONFIG, PARALLEL_CONFIG
from .utils import logger

# 全局 API 请求计数器
api_request_count = 0
api_request_lock = threading.Lock()

# 重置 API 请求计数器的函数
def reset_api_request_count():
    """重置 API 请求计数器"""
    global api_request_count
    with api_request_lock:
        api_request_count = 0

# 检查 API 请求是否超限
def is_api_request_limit_exceeded():
    """检查 API 请求是否超限"""
    global api_request_count
    with api_request_lock:
        return api_request_count >= PARALLEL_CONFIG['api_request_limit']

# 增加 API 请求计数
def increment_api_request_count():
    """增加 API 请求计数"""
    global api_request_count
    with api_request_lock:
        api_request_count += 1
        return api_request_count

def update_stock_basic():
    """更新证券基本资料"""
    logger.info(f"开始更新证券基本资料: {datetime.now()}")
    
    api = BaostockAPI()
    db = SessionLocal()
    
    try:
        # 获取证券基本资料
        stock_basic_data = api.get_stock_basic()
        if stock_basic_data is None:
            logger.error("获取证券基本资料失败")
            return
        
        # 处理数据
        for _, row in stock_basic_data.iterrows():
            code = row['code']
            code_name = row['code_name']
            ipo_date = row['ipoDate'] if row['ipoDate'] else None
            out_date = row['outDate'] if row['outDate'] else None
            type_ = int(row['type'])
            status = int(row['status'])
            
            # 转换日期格式
            if ipo_date:
                ipo_date = datetime.strptime(ipo_date, '%Y-%m-%d').date()
            if out_date:
                out_date = datetime.strptime(out_date, '%Y-%m-%d').date()
            
            # 查找数据库中是否存在
            existing_stock = db.query(StockBasic).filter(StockBasic.code == code).first()
            
            if existing_stock:
                # 更新现有数据
                existing_stock.code_name = code_name
                existing_stock.ipo_date = ipo_date
                existing_stock.out_date = out_date
                existing_stock.type = type_
                existing_stock.status = status
            else:
                # 插入新数据
                new_stock = StockBasic(
                    code=code,
                    code_name=code_name,
                    ipo_date=ipo_date,
                    out_date=out_date,
                    type=type_,
                    status=status
                )
                db.add(new_stock)
        
        db.commit()
        logger.info(f"证券基本资料更新完成: {datetime.now()}")
    except Exception as e:
        db.rollback()
        logger.error(f"更新证券基本资料失败: {e}")
    finally:
        db.close()
        api.logout()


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

def process_stock_k_data(stock, frequency="d", adjustflag="3"):
    """处理单个股票的 K 线数据"""
    # 检查 API 请求是否超限
    if is_api_request_limit_exceeded():
        logger.warning(f"API 请求已超限，停止处理 {stock.code}")
        return []
    
    code = stock.code
    end_date = datetime.now().strftime('%Y-%m-%d')
    
    # 获取对应的模型
    k_data_model = get_k_data_model(frequency, adjustflag)
    
    # 创建数据库会话
    db = SessionLocal()
    api = BaostockAPI()
    
    k_data_list = []
    
    try:
        # 获取该股票的最新 K 线数据日期
        latest_k_data = db.query(k_data_model).filter(
            k_data_model.code == code
        ).order_by(desc(k_data_model.date)).first()
        
        # 确定开始日期
        if latest_k_data:
            # 从最新日期的下一天开始
            start_date = (latest_k_data.date + timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            # 从上市日期开始
            if stock.ipo_date:
                start_date = stock.ipo_date.strftime('%Y-%m-%d')
            else:
                # 如果没有上市日期，从 2015-01-01 开始
                start_date = '2015-01-01'
        
        # 如果开始日期大于结束日期，跳过
        if start_date > end_date:
            return []
        
        # 增加 API 请求计数
        increment_api_request_count()
        
        # 获取 K 线数据
        k_data = api.get_stock_k_data(code, start_date, end_date, frequency=frequency, adjustflag=adjustflag)
        if k_data is None:
            logger.error(f"获取 {code} {frequency} K 线数据失败（复权类型：{adjustflag}）")
            return []
        
        # 处理数据
        for _, row in k_data.iterrows():
            date = datetime.strptime(row['date'], '%Y-%m-%d').date()
            code = row['code']
            open_ = float(row['open']) if row['open'] else 0.0
            high = float(row['high']) if row['high'] else 0.0
            low = float(row['low']) if row['low'] else 0.0
            close = float(row['close']) if row['close'] else 0.0
            preclose = float(row['preclose']) if row['preclose'] else 0.0
            volume = int(row['volume']) if row['volume'] else 0
            amount = float(row['amount']) if row['amount'] else 0.0
            turn = float(row['turn']) if row['turn'] else None
            tradestatus = int(row['tradestatus']) if row['tradestatus'] else 1
            pct_chg = float(row['pctChg']) if row['pctChg'] else 0.0
            is_st = int(row['isST']) if row['isST'] else 0
            
            # 检查是否已存在
            existing_k_data = db.query(k_data_model).filter(
                k_data_model.code == code,
                k_data_model.date == date
            ).first()
            
            if not existing_k_data:
                data = {
                    'date': date,
                    'code': code,
                    'open': open_,
                    'high': high,
                    'low': low,
                    'close': close,
                    'preclose': preclose,
                    'volume': volume,
                    'amount': amount,
                    'turn': turn,
                    'tradestatus': tradestatus,
                    'pct_chg': pct_chg,
                    'is_st': is_st
                }
                
                # 对于分钟级数据，添加时间字段
                if frequency in ['5', '15', '30', '60'] and 'time' in row:
                    data['time'] = row['time']
                
                k_data_list.append(data)
    except Exception as e:
        logger.error(f"处理 {code} {frequency} K 线数据失败（复权类型：{adjustflag}）: {e}")
    finally:
        db.close()
        api.logout()
    
    return k_data_list

def update_stock_k_data(frequency="d"):
    """更新 A 股 K 线数据"""
    logger.info(f"开始更新 A 股 {frequency} K 线数据: {datetime.now()}")
    
    # 重置 API 请求计数器
    reset_api_request_count()
    
    # 复权类型列表：1-后复权，2-前复权，3-不复权
    adjustflags = ['1', '2', '3']
    
    db = SessionLocal()
    
    try:
        # 获取所有上市的股票
        stocks = db.query(StockBasic).filter(StockBasic.status == 1).all()
        logger.info(f"共 {len(stocks)} 只股票需要更新 {frequency} K 线数据")
        
        # 对每种复权类型分别处理
        for adjustflag in adjustflags:
            logger.info(f"开始处理复权类型 {adjustflag} 的 {frequency} K 线数据")
            
            # 获取对应的模型
            k_data_model = get_k_data_model(frequency, adjustflag)
            
            # 使用线程池并行处理
            with ThreadPoolExecutor(max_workers=PARALLEL_CONFIG['max_workers']) as executor:
                # 提交所有任务
                future_to_stock = {
                    executor.submit(process_stock_k_data, stock, frequency, adjustflag): stock 
                    for stock in stocks
                }
                
                # 收集所有结果
                all_k_data = []
                for future in as_completed(future_to_stock):
                    stock = future_to_stock[future]
                    try:
                        k_data = future.result()
                        all_k_data.extend(k_data)
                    except Exception as e:
                        logger.error(f"处理 {stock.code} 时发生异常: {e}")
            
            # 批量插入数据
            if all_k_data:
                logger.info(f"共获取 {len(all_k_data)} 条 {frequency} K 线数据（复权类型：{adjustflag}），开始批量插入")
                
                # 获取当前最大 id
                max_id_result = db.query(func.max(k_data_model.id)).scalar()
                current_id = max_id_result if max_id_result else 0
                
                for data in all_k_data:
                    current_id += 1
                    data['id'] = current_id
                    new_k_data = k_data_model(**data)
                    db.add(new_k_data)
                db.commit()
                logger.info("批量插入完成")
            
    except Exception as e:
        db.rollback()
        logger.error(f"更新 A 股 {frequency} K 线数据失败: {e}")
    finally:
        db.close()
    
    logger.info(f"A 股 {frequency} K 线数据更新完成: {datetime.now()}")
    logger.info(f"今日 API 请求次数: {api_request_count}")


def update_stock_k_data_daily():
    """更新 A 股日线数据"""
    update_stock_k_data(frequency="d")


def update_stock_k_data_weekly():
    """更新 A 股周线数据"""
    update_stock_k_data(frequency="w")


def update_stock_k_data_monthly():
    """更新 A 股月线数据"""
    update_stock_k_data(frequency="m")


def update_stock_k_data_5min():
    """更新 A 股 5 分钟 K 线数据"""
    update_stock_k_data(frequency="5")


def update_stock_k_data_15min():
    """更新 A 股 15 分钟 K 线数据"""
    update_stock_k_data(frequency="15")


def update_stock_k_data_30min():
    """更新 A 股 30 分钟 K 线数据"""
    update_stock_k_data(frequency="30")


def update_stock_k_data_60min():
    """更新 A 股 60 分钟 K 线数据"""
    update_stock_k_data(frequency="60")


def setup_scheduler():
    """设置定时任务调度器"""
    scheduler = BackgroundScheduler()
    
    # 添加证券基本资料更新任务（每周日晚10点）
    if SCHEDULER_CONFIG['stock_basic_update'].get('enabled', True):
        scheduler.add_job(
            update_stock_basic,
            CronTrigger.from_crontab(SCHEDULER_CONFIG['stock_basic_update']['cron']),
            id='update_stock_basic',
            name='更新证券基本资料',
            replace_existing=True
        )
        logger.info("已添加证券基本资料更新任务")
    else:
        logger.info("证券基本资料更新任务已禁用")
    
    # 添加 A 股日线数据更新任务（每天晚上7点）
    if SCHEDULER_CONFIG['stock_k_data_daily_update'].get('enabled', True):
        scheduler.add_job(
            update_stock_k_data_daily,
            CronTrigger.from_crontab(SCHEDULER_CONFIG['stock_k_data_daily_update']['cron']),
            id='update_stock_k_data_daily',
            name='更新 A 股日线数据',
            replace_existing=True
        )
        logger.info("已添加 A 股日线数据更新任务")
    else:
        logger.info("A 股日线数据更新任务已禁用")
    
    # 添加 A 股周线数据更新任务（每周六晚上7点）
    if SCHEDULER_CONFIG['stock_k_data_weekly_update'].get('enabled', True):
        scheduler.add_job(
            update_stock_k_data_weekly,
            CronTrigger.from_crontab(SCHEDULER_CONFIG['stock_k_data_weekly_update']['cron']),
            id='update_stock_k_data_weekly',
            name='更新 A 股周线数据',
            replace_existing=True
        )
        logger.info("已添加 A 股周线数据更新任务")
    else:
        logger.info("A 股周线数据更新任务已禁用")
    
    # 添加 A 股月线数据更新任务（每月第1天晚上7点）
    if SCHEDULER_CONFIG['stock_k_data_monthly_update'].get('enabled', True):
        scheduler.add_job(
            update_stock_k_data_monthly,
            CronTrigger.from_crontab(SCHEDULER_CONFIG['stock_k_data_monthly_update']['cron']),
            id='update_stock_k_data_monthly',
            name='更新 A 股月线数据',
            replace_existing=True
        )
        logger.info("已添加 A 股月线数据更新任务")
    else:
        logger.info("A 股月线数据更新任务已禁用")
    
    # 添加 A 股 5 分钟 K 线数据更新任务（每天晚上8点）
    if SCHEDULER_CONFIG['stock_k_data_5min_update'].get('enabled', False):
        scheduler.add_job(
            update_stock_k_data_5min,
            CronTrigger.from_crontab(SCHEDULER_CONFIG['stock_k_data_5min_update']['cron']),
            id='update_stock_k_data_5min',
            name='更新 A 股 5 分钟 K 线数据',
            replace_existing=True
        )
        logger.info("已添加 A 股 5 分钟 K 线数据更新任务")
    else:
        logger.info("A 股 5 分钟 K 线数据更新任务已禁用")
    
    # 添加 A 股 15 分钟 K 线数据更新任务（每天晚上9点）
    if SCHEDULER_CONFIG['stock_k_data_15min_update'].get('enabled', False):
        scheduler.add_job(
            update_stock_k_data_15min,
            CronTrigger.from_crontab(SCHEDULER_CONFIG['stock_k_data_15min_update']['cron']),
            id='update_stock_k_data_15min',
            name='更新 A 股 15 分钟 K 线数据',
            replace_existing=True
        )
        logger.info("已添加 A 股 15 分钟 K 线数据更新任务")
    else:
        logger.info("A 股 15 分钟 K 线数据更新任务已禁用")
    
    # 添加 A 股 30 分钟 K 线数据更新任务（每天晚上10点）
    if SCHEDULER_CONFIG['stock_k_data_30min_update'].get('enabled', False):
        scheduler.add_job(
            update_stock_k_data_30min,
            CronTrigger.from_crontab(SCHEDULER_CONFIG['stock_k_data_30min_update']['cron']),
            id='update_stock_k_data_30min',
            name='更新 A 股 30 分钟 K 线数据',
            replace_existing=True
        )
        logger.info("已添加 A 股 30 分钟 K 线数据更新任务")
    else:
        logger.info("A 股 30 分钟 K 线数据更新任务已禁用")
    
    # 添加 A 股 60 分钟 K 线数据更新任务（每天晚上11点）
    if SCHEDULER_CONFIG['stock_k_data_60min_update'].get('enabled', False):
        scheduler.add_job(
            update_stock_k_data_60min,
            CronTrigger.from_crontab(SCHEDULER_CONFIG['stock_k_data_60min_update']['cron']),
            id='update_stock_k_data_60min',
            name='更新 A 股 60 分钟 K 线数据',
            replace_existing=True
        )
        logger.info("已添加 A 股 60 分钟 K 线数据更新任务")
    else:
        logger.info("A 股 60 分钟 K 线数据更新任务已禁用")
    
    return scheduler
