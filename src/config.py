import os
from dotenv import load_dotenv

load_dotenv()

# DuckDB 数据库配置
DUCKDB_PATH = os.getenv('DUCKDB_PATH', 'data/qfin_data.duckdb')
DATABASE_URL = f"duckdb:///{DUCKDB_PATH}"

# 数据库配置（保留兼容性）
DATABASE_CONFIG = {
    'path': DUCKDB_PATH,
    'database': os.path.basename(DUCKDB_PATH)
}

# 定时任务配置
SCHEDULER_CONFIG = {
    'stock_basic_update': {
        'cron': '0 22 * * 0',  # 每周日晚10点
        'enabled': True  # 启用
    },
    'stock_k_data_daily_update': {
        'cron': '0 19 * * *',  # 每天晚上7点
        'enabled': True  # 启用
    },
    'stock_k_data_weekly_update': {
        'cron': '0 19 * * 6',  # 每周六晚上7点
        'enabled': True  # 启用
    },
    'stock_k_data_monthly_update': {
        'cron': '0 19 1 * *',  # 每月第1天晚上7点
        'enabled': True  # 启用
    },
    'stock_k_data_5min_update': {
        'cron': '0 20 * * *',  # 每天晚上8点
        'enabled': False  # 不启用
    },
    'stock_k_data_15min_update': {
        'cron': '0 21 * * *',  # 每天晚上9点
        'enabled': False  # 不启用
    },
    'stock_k_data_30min_update': {
        'cron': '0 22 * * *',  # 每天晚上10点
        'enabled': False  # 不启用
    },
    'stock_k_data_60min_update': {
        'cron': '0 23 * * *',  # 每天晚上11点
        'enabled': False  # 不启用
    }
}

# 并行下载配置
PARALLEL_CONFIG = {
    'max_workers': int(os.getenv('MAX_WORKERS', '5')),  # 最大并行下载数量
    'api_request_limit': int(os.getenv('API_REQUEST_LIMIT', '70000'))  # 每天 API 请求限制
}

# 日志配置
LOG_CONFIG = {
    'level': os.getenv('LOG_LEVEL', 'INFO'),
    'file_pattern': os.getenv('LOG_FILE_PATTERN', 'qfin_data_{date}.log'),
    'format': '%(asctime)s %(module)s:%(lineno)d %(levelname)s - %(message)s'
}
