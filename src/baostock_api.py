import baostock as bs
import pandas as pd
from datetime import datetime

from .utils import logger

class BaostockAPI:
    """Baostock API 调用类"""
    
    def __init__(self):
        self.logged_in = False
    
    def login(self):
        """登录 baostock 系统"""
        if not self.logged_in:
            lg = bs.login()
            if lg.error_code == '0':
                self.logged_in = True
                logger.info('baostock 登录成功')
            else:
                logger.error(f'baostock 登录失败: {lg.error_msg}')
                raise Exception(f'baostock 登录失败: {lg.error_msg}')
        return self.logged_in
    
    def logout(self):
        """登出 baostock 系统"""
        if self.logged_in:
            bs.logout()
            self.logged_in = False
            logger.info('baostock 登出成功')
    
    def get_stock_basic(self):
        """获取证券基本资料"""
        self.login()
        
        rs = bs.query_stock_basic()
        if rs.error_code != '0':
            logger.error(f'获取证券基本资料失败: {rs.error_msg}')
            return None
        
        data_list = []
        while (rs.error_code == '0') & rs.next():
            data_list.append(rs.get_row_data())
        
        result = pd.DataFrame(data_list, columns=rs.fields)
        return result
    
    def get_stock_k_data(self, code, start_date, end_date, frequency="d", adjustflag="3"):
        """
        获取 A 股历史 K 线数据
        
        参数:
        code: 证券代码
        start_date: 开始日期 (YYYY-MM-DD)
        end_date: 结束日期 (YYYY-MM-DD)
        frequency: 数据类型，默认为d，日k线；d=日k线、w=周、m=月、5=5分钟、15=15分钟、30=30分钟、60=60分钟k线数据
        adjustflag: 复权类型，默认不复权：3；1：后复权；2：前复权
        """
        self.login()
        
        # 根据频率选择不同的指标
        if frequency in ['5', '15', '30', '60']:
            # 分钟线指标
            fields = "date,time,code,open,high,low,close,volume,amount,adjustflag"
        else:
            # 日线、周线、月线指标
            fields = "date,code,open,high,low,close,preclose,volume,amount,adjustflag,turn,tradestatus,pctChg,isST"
        
        rs = bs.query_history_k_data_plus(
            code,
            fields,
            start_date=start_date,
            end_date=end_date,
            frequency=frequency,
            adjustflag=adjustflag
        )
        
        if rs.error_code != '0':
            logger.error(f'获取 {code} K 线数据失败: {rs.error_msg}')
            return None
        
        data_list = []
        while (rs.error_code == '0') & rs.next():
            data_list.append(rs.get_row_data())
        
        result = pd.DataFrame(data_list, columns=rs.fields)
        return result
