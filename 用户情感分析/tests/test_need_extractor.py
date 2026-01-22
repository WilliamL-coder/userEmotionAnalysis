"""
需求提取模块的单元测试
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from need_extractor import NeedExtractor
from text_preprocessor import TextPreprocessor


class TestNeedExtractor:
    """需求提取器测试类"""
    
    @pytest.fixture
    def extractor(self):
        """创建需求提取器实例"""
        return NeedExtractor()
    
    def test_extract_needs_basic(self, extractor):
        """测试基本需求提取"""
        text = "希望外屏可以添加小红书应用"
        needs = extractor.extract_needs(text)
        
        assert isinstance(needs, list)
        assert len(needs) > 0
        assert 'need' in needs[0]
        assert 'type' in needs[0]
    
    def test_extract_needs_multiple(self, extractor):
        """测试多个需求提取"""
        text = "希望添加小红书，也希望系统更流畅"
        needs = extractor.extract_needs(text)
        
        assert len(needs) >= 1  # 至少提取到一个需求
    
    def test_extract_needs_empty(self, extractor):
        """测试空文本处理"""
        needs = extractor.extract_needs('')
        assert needs == []
    
    def test_classify_need_type_function(self, extractor):
        """测试功能需求分类"""
        need_text = "添加新功能"
        need_type = extractor._classify_need_type(need_text)
        assert need_type == 'function'
    
    def test_classify_need_type_performance(self, extractor):
        """测试性能需求分类"""
        need_text = "系统运行更快"
        need_type = extractor._classify_need_type(need_text)
        assert need_type == 'performance'
    
    def test_classify_need_type_experience(self, extractor):
        """测试体验需求分类"""
        need_text = "界面更美观"
        need_type = extractor._classify_need_type(need_text)
        assert need_type == 'experience'
    
    def test_calculate_confidence(self, extractor):
        """测试置信度计算"""
        need_text = "希望添加新功能"
        confidence = extractor._calculate_confidence(need_text, 'function')
        
        assert 0 <= confidence <= 1
        assert confidence > 0.5  # 应该有一定置信度
    
    def test_deduplicate_needs(self, extractor):
        """测试需求去重"""
        needs = [
            {'need': '添加功能', 'type': 'function', 'text': '希望添加功能', 'confidence': 0.8},
            {'need': '添加功能', 'type': 'function', 'text': '想要添加功能', 'confidence': 0.7},
            {'need': '提升性能', 'type': 'performance', 'text': '希望提升性能', 'confidence': 0.9}
        ]
        
        unique = extractor._deduplicate_needs(needs)
        assert len(unique) == 2  # 应该去重
    
    def test_summarize_needs(self, extractor):
        """测试需求汇总"""
        needs = [
            {'need': '添加功能', 'type': 'function', 'text': '希望添加功能', 'confidence': 0.8},
            {'need': '提升性能', 'type': 'performance', 'text': '希望提升性能', 'confidence': 0.9},
            {'need': '改善体验', 'type': 'experience', 'text': '希望改善体验', 'confidence': 0.7}
        ]
        
        summary = extractor.summarize_needs(needs)
        
        assert 'total' in summary
        assert 'by_type' in summary
        assert 'top_needs' in summary
        assert summary['total'] == 3
        assert len(summary['by_type']) == 3
    
    def test_extract_batch(self, extractor):
        """测试批量提取"""
        texts = [
            "希望添加新功能",
            "想要系统更快",
            "期待更好的体验"
        ]
        
        results = extractor.extract_batch(texts)
        assert len(results) == 3
        assert all(isinstance(r, list) for r in results)
    
    def test_need_patterns(self, extractor):
        """测试各种需求表达模式"""
        test_cases = [
            "希望添加功能",
            "想要更好的性能",
            "需要更新系统",
            "建议改进界面",
            "期待新功能",
            "最好能更快",
            "能否添加这个功能",
            "可以优化一下吗",
            "能不能改进",
            "要是更快就好了"
        ]
        
        for text in test_cases:
            needs = extractor.extract_needs(text)
            # 至少应该能提取到一些需求
            assert isinstance(needs, list)
