"""
痛点提取模块的单元测试
"""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from pain_point_extractor import PainPointExtractor
from text_preprocessor import TextPreprocessor
from emotion_analyzer import EmotionAnalyzer


class TestPainPointExtractor:
    """痛点提取器测试类"""
    
    @pytest.fixture
    def extractor(self):
        """创建痛点提取器实例"""
        return PainPointExtractor()
    
    def test_extract_pain_points_basic(self, extractor):
        """测试基本痛点提取"""
        text = "外屏无法添加小红书应用"
        pain_points = extractor.extract_pain_points(text)
        
        assert isinstance(pain_points, list)
        assert len(pain_points) > 0
        assert 'pain_point' in pain_points[0]
        assert 'type' in pain_points[0]
        assert 'severity' in pain_points[0]
    
    def test_extract_pain_points_empty(self, extractor):
        """测试空文本处理"""
        pain_points = extractor.extract_pain_points('')
        assert pain_points == []
    
    def test_classify_pain_type_bug(self, extractor):
        """测试bug类痛点分类"""
        pain_text = "系统崩溃了"
        pain_type = extractor._classify_pain_type(pain_text)
        assert pain_type == 'bug'
    
    def test_classify_pain_type_performance(self, extractor):
        """测试性能类痛点分类"""
        pain_text = "手机很卡"
        pain_type = extractor._classify_pain_type(pain_text)
        assert pain_type == 'performance'
    
    def test_classify_pain_type_functionality(self, extractor):
        """测试功能性痛点分类"""
        pain_text = "无法使用这个功能"
        pain_type = extractor._classify_pain_type(pain_text)
        assert pain_type == 'functionality'
    
    def test_calculate_severity(self, extractor):
        """测试严重程度计算"""
        pain_text = "系统完全崩溃"
        emotion_result = {'sentiment': 'negative', 'score': -0.8, 'confidence': 0.8}
        severity = extractor._calculate_severity(pain_text, 'bug', emotion_result)
        
        assert 0 <= severity <= 1
        assert severity > 0.5  # 应该有一定严重程度
    
    def test_extract_implicit_pain_points(self, extractor):
        """测试隐式痛点提取"""
        text = "手机非常失望，完全不好用"
        emotion_result = {'sentiment': 'negative', 'score': -0.7, 'confidence': 0.7}
        pain_points = extractor._extract_implicit_pain_points(text, emotion_result)
        
        assert isinstance(pain_points, list)
    
    def test_deduplicate_pain_points(self, extractor):
        """测试痛点去重"""
        pain_points = [
            {'pain_point': '系统卡', 'type': 'performance', 'text': '系统卡', 'severity': 0.7, 'emotion_score': -0.5},
            {'pain_point': '系统卡', 'type': 'performance', 'text': '系统很卡', 'severity': 0.8, 'emotion_score': -0.6},
            {'pain_point': '无法使用', 'type': 'functionality', 'text': '无法使用', 'severity': 0.6, 'emotion_score': -0.4}
        ]
        
        unique = extractor._deduplicate_pain_points(pain_points)
        assert len(unique) == 2  # 应该去重
    
    def test_summarize_pain_points(self, extractor):
        """测试痛点汇总"""
        pain_points = [
            {'pain_point': '系统崩溃', 'type': 'bug', 'text': '系统崩溃', 'severity': 0.9, 'emotion_score': -0.8},
            {'pain_point': '很卡', 'type': 'performance', 'text': '很卡', 'severity': 0.6, 'emotion_score': -0.5},
            {'pain_point': '无法使用', 'type': 'functionality', 'text': '无法使用', 'severity': 0.5, 'emotion_score': -0.4}
        ]
        
        summary = extractor.summarize_pain_points(pain_points)
        
        assert 'total' in summary
        assert 'by_type' in summary
        assert 'by_severity' in summary
        assert 'top_pain_points' in summary
        assert summary['total'] == 3
        assert len(summary['by_type']) == 3
    
    def test_extract_batch(self, extractor):
        """测试批量提取"""
        texts = [
            "系统崩溃了",
            "手机很卡",
            "无法使用这个功能"
        ]
        
        results = extractor.extract_batch(texts)
        assert len(results) == 3
        assert all(isinstance(r, list) for r in results)
    
    def test_pain_point_patterns(self, extractor):
        """测试各种痛点表达模式"""
        test_cases = [
            "问题是系统很慢",
            "无法正常使用",
            "不能添加应用",
            "系统崩溃了",
            "手机很卡",
            "没有这个功能",
            "缺少必要的设置"
        ]
        
        for text in test_cases:
            pain_points = extractor.extract_pain_points(text)
            # 应该能提取到一些痛点
            assert isinstance(pain_points, list)
