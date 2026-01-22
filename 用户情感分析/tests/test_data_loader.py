"""
数据加载模块的单元测试
"""

import pytest
import pandas as pd
import os
import sys
from pathlib import Path

# 添加src目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from data_loader import DataLoader


class TestDataLoader:
    """数据加载器测试类"""
    
    @pytest.fixture
    def sample_data(self):
        """创建测试用的示例数据"""
        return pd.DataFrame({
            '机型': ['X Flip', 'X Flip', 'X Pro'],
            'IMEI': ['imei1', 'imei2', 'imei3'],
            '日期': ['2023-04-28', '2023-04-29', '2023-04-30'],
            '类别': ['内置程序', '性能', '内置程序'],
            '描述': ['外屏没有小红书应用', '手机很卡', '']  # 最后一个是空描述
        })
    
    @pytest.fixture
    def temp_excel_file(self, tmp_path, sample_data):
        """创建临时Excel文件用于测试"""
        file_path = tmp_path / 'test_data.xlsx'
        sample_data.to_excel(file_path, index=False)
        return str(file_path)
    
    def test_load_success(self, temp_excel_file):
        """测试成功加载数据"""
        loader = DataLoader(temp_excel_file)
        data = loader.load()
        
        assert isinstance(data, pd.DataFrame)
        assert len(data) == 2  # 应该过滤掉空描述
        assert '机型' in data.columns
        assert '描述' in data.columns
    
    def test_load_file_not_found(self):
        """测试文件不存在的情况"""
        loader = DataLoader('nonexistent_file.xlsx')
        with pytest.raises(FileNotFoundError):
            loader.load()
    
    def test_load_missing_columns(self, tmp_path):
        """测试缺少必需列的情况"""
        # 创建缺少必需列的数据
        incomplete_data = pd.DataFrame({
            '机型': ['X Flip'],
            '日期': ['2023-04-28']
            # 缺少 '类别' 和 '描述'
        })
        file_path = tmp_path / 'incomplete.xlsx'
        incomplete_data.to_excel(file_path, index=False)
        
        loader = DataLoader(str(file_path))
        with pytest.raises(ValueError, match="缺少必需的列"):
            loader.load()
    
    def test_get_data_before_load(self):
        """测试在加载前获取数据"""
        loader = DataLoader('dummy.xlsx')
        with pytest.raises(ValueError, match="数据尚未加载"):
            loader.get_data()
    
    def test_get_stats(self, temp_excel_file):
        """测试获取统计信息"""
        loader = DataLoader(temp_excel_file)
        loader.load()
        stats = loader.get_stats()
        
        assert '总记录数' in stats
        assert '机型数量' in stats
        assert '类别数量' in stats
        assert stats['总记录数'] == 2
    
    def test_filter_empty_descriptions(self, temp_excel_file):
        """测试过滤空描述"""
        loader = DataLoader(temp_excel_file)
        data = loader.load()
        
        # 应该过滤掉空描述
        assert len(data) == 2
        assert all(data['描述'].str.strip() != '')
