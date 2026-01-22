"""
文本预处理模块的单元测试
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from text_preprocessor import TextPreprocessor


class TestTextPreprocessor:
    """文本预处理器测试类"""
    
    @pytest.fixture
    def preprocessor(self):
        """创建预处理器实例"""
        return TextPreprocessor()
    
    def test_clean_text_basic(self, preprocessor):
        """测试基本文本清洗"""
        text = "这是  一个测试_x0000_文本"
        cleaned = preprocessor.clean_text(text)
        assert '_x0000_' not in cleaned
        assert '  ' not in cleaned
    
    def test_clean_text_empty(self, preprocessor):
        """测试空文本处理"""
        assert preprocessor.clean_text('') == ''
        assert preprocessor.clean_text('   ') == ''
        assert preprocessor.clean_text(None) == ''
    
    def test_clean_text_special_chars(self, preprocessor):
        """测试特殊字符处理"""
        text = "测试@#$%^&*()文本"
        cleaned = preprocessor.clean_text(text)
        # 应该保留中文和基本标点
        assert '测试' in cleaned
        assert '文本' in cleaned
    
    def test_segment_basic(self, preprocessor):
        """测试基本分词"""
        text = "外屏没有小红书应用"
        words = preprocessor.segment(text)
        assert len(words) > 0
        assert isinstance(words, list)
    
    def test_segment_remove_stop_words(self, preprocessor):
        """测试移除停用词"""
        text = "我的手机很好"
        words = preprocessor.segment(text, remove_stop_words=True)
        # "的"应该被移除
        assert '的' not in words
    
    def test_segment_keep_stop_words(self, preprocessor):
        """测试保留停用词"""
        text = "我的手机很好"
        words = preprocessor.segment(text, remove_stop_words=False)
        # 应该包含更多词
        assert len(words) >= len(preprocessor.segment(text, remove_stop_words=True))
    
    def test_extract_key_phrases(self, preprocessor):
        """测试关键短语提取"""
        text = "外屏没有小红书应用，无法正常使用"
        phrases = preprocessor.extract_key_phrases(text)
        assert isinstance(phrases, list)
        assert len(phrases) > 0
    
    def test_extract_key_phrases_short_text(self, preprocessor):
        """测试短文本的短语提取"""
        text = "好"
        phrases = preprocessor.extract_key_phrases(text, min_length=2)
        # 太短的文本应该返回空列表
        assert len(phrases) == 0
    
    def test_preprocess_batch(self, preprocessor):
        """测试批量预处理"""
        texts = [
            "文本1_x0000_",
            "文本2  有空格",
            "文本3"
        ]
        cleaned = preprocessor.preprocess_batch(texts)
        assert len(cleaned) == 3
        assert all('_x0000_' not in t for t in cleaned)
        assert all('  ' not in t for t in cleaned)
    
    def test_custom_stop_words(self):
        """测试自定义停用词"""
        custom_stop = ['测试词']
        preprocessor = TextPreprocessor(custom_stop_words=custom_stop)
        text = "这是一个测试词"
        words = preprocessor.segment(text)
        assert '测试词' not in words
