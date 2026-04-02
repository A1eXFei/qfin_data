from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError, OperationalError
from urllib.parse import urlparse

from .config import DATABASE_URL
from .models import Base

# 创建数据库引擎
engine = create_engine(DATABASE_URL)

# 创建会话工厂
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_database_if_not_exists():
    """如果数据库不存在，则创建它"""
    # 导入 logger
    from .utils import logger
    
    # 解析数据库 URL
    parsed_url = urlparse(DATABASE_URL)
    db_name = parsed_url.path[1:]  # 去掉开头的 '/' 字符
    
    # 构建连接到默认 postgres 数据库的 URL
    default_url = f"{parsed_url.scheme}://{parsed_url.netloc}/postgres"
    
    try:
        # 连接到默认数据库
        default_engine = create_engine(default_url)
        with default_engine.connect() as conn:
            # 检查数据库是否存在
            result = conn.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s", 
                (db_name,)
            )
            if not result.fetchone():
                # 创建数据库
                conn.execute(f"CREATE DATABASE {db_name}")
                logger.info(f"数据库 {db_name} 创建成功")
            else:
                logger.info(f"数据库 {db_name} 已存在")
    except Exception as e:
        logger.error(f"创建数据库失败: {e}")
        raise

def init_db():
    """初始化数据库和表结构"""
    # 导入 logger
    from .utils import logger
    
    try:
        # 尝试连接数据库
        with engine.connect() as conn:
            pass
    except OperationalError as e:
        # 如果是数据库不存在的错误，创建数据库
        if "database does not exist" in str(e):
            logger.info("数据库不存在，正在创建...")
            create_database_if_not_exists()
        else:
            raise
    
    try:
        # 创建所有表
        Base.metadata.create_all(bind=engine)
        logger.info("数据库表结构初始化成功")
    except SQLAlchemyError as e:
        logger.error(f"数据库表结构初始化失败: {e}")
        raise
