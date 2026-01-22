"""
数据加载模块
负责从Excel文件加载和验证数据
"""

import pandas as pd
from typing import Optional, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataLoader:
    """数据加载器，负责加载和验证用户反馈数据"""
    
    REQUIRED_COLUMNS = ['机型', '日期', '类别', '描述']
    
    def __init__(self, file_path: str):
        """
        初始化数据加载器
        
        Args:
            file_path: Excel文件路径
        """
        self.file_path = file_path
        self.data: Optional[pd.DataFrame] = None
    
    def load(self) -> pd.DataFrame:
        """
        加载Excel数据
        
        Returns:
            包含用户反馈数据的DataFrame
            
        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 缺少必需的列
        """
        try:
            logger.info(f"正在加载数据文件: {self.file_path}")
            self.data = pd.read_excel(self.file_path)
            
            # 验证必需的列是否存在
            missing_columns = set(self.REQUIRED_COLUMNS) - set(self.data.columns)
            if missing_columns:
                raise ValueError(f"缺少必需的列: {missing_columns}")
            
            # 清理数据：移除描述为空的行
            initial_count = len(self.data)
            self.data = self.data[self.data['描述'].notna() & (self.data['描述'].str.strip() != '')]
            removed_count = initial_count - len(self.data)
            
            if removed_count > 0:
                logger.info(f"移除了 {removed_count} 条空描述记录")
            
            logger.info(f"成功加载 {len(self.data)} 条有效记录")
            return self.data
            
        except FileNotFoundError:
            logger.error(f"文件不存在: {self.file_path}")
            raise
        except Exception as e:
            logger.error(f"加载数据时出错: {str(e)}")
            raise
    
    def get_data(self) -> pd.DataFrame:
        """
        获取已加载的数据
        
        Returns:
            数据DataFrame
            
        Raises:
            ValueError: 数据尚未加载
        """
        if self.data is None:
            raise ValueError("数据尚未加载，请先调用 load() 方法")
        return self.data.copy()
    
    def get_stats(self) -> dict:
        """
        获取数据统计信息
        
        Returns:
            包含统计信息的字典
        """
        if self.data is None:
            raise ValueError("数据尚未加载，请先调用 load() 方法")
        
        return {
            '总记录数': len(self.data),
            '机型数量': self.data['机型'].nunique(),
            '类别数量': self.data['类别'].nunique(),
            '日期范围': {
                '最早': self.data['日期'].min(),
                '最晚': self.data['日期'].max()
            },
            '平均描述长度': self.data['描述'].str.len().mean(),
        }
