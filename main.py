import time
import signal
import sys
import argparse
from src.database import init_db
from src.tasks import setup_scheduler
from src.utils import logger, export_k_data_to_csv


def signal_handler(sig, frame):
    """信号处理函数，用于优雅停止服务"""
    logger.info('正在停止服务...')
    scheduler.shutdown()
    logger.info('服务已停止')
    sys.exit(0)


def main():
    """主函数"""
    global scheduler
    
    logger.info('正在初始化数据库...')
    init_db()
    
    logger.info('正在设置定时任务...')
    scheduler = setup_scheduler()
    
    logger.info('正在启动服务...')
    scheduler.start()
    
    logger.info('服务已启动，按 Ctrl+C 停止')
    
    # 注册信号处理函数
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 保持服务运行
    while True:
        time.sleep(1)


if __name__ == "__main__":
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='金融数据管理工具')
    
    # 添加子命令
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # 启动服务命令
    start_parser = subparsers.add_parser('start', help='启动服务')
    
    # 导出数据命令
    export_parser = subparsers.add_parser('export', help='导出 K 线数据到 CSV')
    export_parser.add_argument('--code', required=True, help='证券代码')
    export_parser.add_argument('--start-date', required=True, help='开始日期 (YYYY-MM-DD)')
    export_parser.add_argument('--end-date', required=True, help='结束日期 (YYYY-MM-DD)')
    export_parser.add_argument('--frequency', required=True, choices=['d', 'w', 'm', '5', '15', '30', '60'], help='K 线类型')
    export_parser.add_argument('--adjustflag', required=True, choices=['1', '2', '3'], help='复权类型')
    
    # 解析命令行参数
    args = parser.parse_args()
    
    if args.command == 'start':
        main()
    
    elif args.command == 'export':
        # 导出数据
        result = export_k_data_to_csv(
            code=args.code,
            start_date=args.start_date,
            end_date=args.end_date,
            frequency=args.frequency,
            adjustflag=args.adjustflag
        )
        
        if result:
            print(f"数据导出成功: {result}")
        else:
            print("数据导出失败")
