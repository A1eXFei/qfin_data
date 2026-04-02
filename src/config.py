import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 数据库配置
DATABASE_CONFIG = {
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres'),
    'host': os.getenv('DB_HOST', 'localhost'),
    'port': os.getenv('DB_PORT', '5432'),
    'database': os.getenv('DB_NAME', 'qfin_data')
}

# 数据库连接字符串
DATABASE_URL = f"postgresql://{DATABASE_CONFIG['user']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"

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
