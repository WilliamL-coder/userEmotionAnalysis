"""
痛点提取模块
从用户反馈中识别和提取用户痛点
"""

import re
from typing import List, Dict, Optional
import logging

from src.text_preprocessor import TextPreprocessor
from src.emotion_analyzer import EmotionAnalyzer

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PainPointExtractor:
    """痛点提取器，识别用户痛点"""
    
    # 问题/痛点表达模式
    PROBLEM_PATTERNS = [
        r'问题[是：:](.+?)',
        r'无法(.+?)',
        r'不能(.+?)',
        r'不行(.+?)',
        r'失败(.+?)',
        r'错误(.+?)',
        r'故障(.+?)',
        r'崩溃(.+?)',
        r'死机(.+?)',
        r'卡[顿住](.+?)',
        r'慢(.+?)',
        r'没有(.+?)',
        r'缺少(.+?)',
        r'缺失(.+?)',
        r'不[支持能](.+?)',
    ]
    
    # 痛点类别关键词
    BUG_KEYWORDS = {
        '错误', '故障', '崩溃', '死机', '异常', 'bug', '问题', '失效'
    }
    
    PERFORMANCE_KEYWORDS = {
        '卡', '慢', '延迟', '卡顿', '卡住', '响应慢', '加载慢'
    }
    
    FUNCTIONALITY_KEYWORDS = {
        '无法', '不能', '不行', '不支持', '没有', '缺少', '缺失'
    }
    
    USABILITY_KEYWORDS = {
        '难用', '复杂', '不方便', '不直观', '难找', '找不到'
    }
    
    def __init__(self, preprocessor: Optional[TextPreprocessor] = None, 
                 emotion_analyzer: Optional[EmotionAnalyzer] = None):
        """
        初始化痛点提取器
        
        Args:
            preprocessor: 文本预处理器实例
            emotion_analyzer: 情感分析器实例
        """
        self.preprocessor = preprocessor or TextPreprocessor()
        self.emotion_analyzer = emotion_analyzer or EmotionAnalyzer(self.preprocessor)
        # 编译正则表达式
        self.compiled_patterns = [re.compile(pattern) for pattern in self.PROBLEM_PATTERNS]
    
    def extract_pain_points(self, text: str) -> List[Dict[str, any]]:
        """
        提取用户痛点
        
        Args:
            text: 文本内容
            
        Returns:
            痛点列表，每个元素包含：
            {
                'pain_point': 痛点内容,
                'type': 痛点类型 ('bug'/'performance'/'functionality'/'usability'/'other'),
                'text': 原始文本片段,
                'severity': 严重程度 (0到1),
                'emotion_score': 相关情感得分
            }
        """
        if not text or not text.strip():
            return []
        
        pain_points = []
        cleaned_text = self.preprocessor.clean_text(text)
        
        # 分析整体情感
        emotion_result = self.emotion_analyzer.analyze_sentiment(text)
        
        # 使用模式匹配提取痛点
        for pattern in self.compiled_patterns:
            matches = pattern.finditer(cleaned_text)
            for match in matches:
                pain_text = match.group(1) if match.lastindex else match.group(0)
                pain_text = pain_text.strip()
                
                if len(pain_text) < 2:  # 太短的痛点忽略
                    continue
                
                # 确定痛点类型
                pain_type = self._classify_pain_type(pain_text)
                
                # 计算严重程度
                severity = self._calculate_severity(pain_text, pain_type, emotion_result)
                
                pain_points.append({
                    'pain_point': pain_text,
                    'type': pain_type,
                    'text': match.group(0),
                    'severity': severity,
                    'emotion_score': emotion_result['score']
                })
        
        # 如果没有通过模式匹配到痛点，但情感是负面的，尝试提取关键问题
        if not pain_points and emotion_result['sentiment'] == 'negative':
            pain_points.extend(self._extract_implicit_pain_points(text, emotion_result))
        
        # 去重
        unique_pain_points = self._deduplicate_pain_points(pain_points)
        
        return unique_pain_points
    
    def _classify_pain_type(self, pain_text: str) -> str:
        """
        分类痛点类型
        
        Args:
            pain_text: 痛点文本
            
        Returns:
            痛点类型
        """
        # 分类时不过滤单字词
        words = self.preprocessor.segment(pain_text, remove_stop_words=False)
        words = [w for w in words if w not in self.preprocessor.STOP_WORDS]
        word_set = set(words)
        # 同时检查词中是否包含关键词（处理"很卡"这种情况）
        text = ''.join(words)
        
        # 检查bug类痛点
        if word_set & self.BUG_KEYWORDS or any(kw in text for kw in self.BUG_KEYWORDS):
            return 'bug'
        
        # 检查性能类痛点
        if word_set & self.PERFORMANCE_KEYWORDS or any(kw in text for kw in self.PERFORMANCE_KEYWORDS):
            return 'performance'
        
        # 检查功能性痛点
        if word_set & self.FUNCTIONALITY_KEYWORDS or any(kw in text for kw in self.FUNCTIONALITY_KEYWORDS):
            return 'functionality'
        
        # 检查可用性痛点
        if word_set & self.USABILITY_KEYWORDS or any(kw in text for kw in self.USABILITY_KEYWORDS):
            return 'usability'
        
        return 'other'
    
    def _calculate_severity(self, pain_text: str, pain_type: str, 
                           emotion_result: Dict) -> float:
        """
        计算痛点严重程度
        
        Args:
            pain_text: 痛点文本
            pain_type: 痛点类型
            emotion_result: 情感分析结果
            
        Returns:
            严重程度 (0到1)
        """
        severity = 0.5  # 基础严重程度
        
        # 情感得分影响（负面情感越强，严重程度越高）
        if emotion_result['sentiment'] == 'negative':
            severity += abs(emotion_result['score']) * 0.3
        
        # 痛点类型影响
        if pain_type == 'bug':
            severity += 0.2  # bug通常更严重
        elif pain_type == 'performance':
            severity += 0.15
        elif pain_type == 'functionality':
            severity += 0.1
        
        # 文本长度影响（描述越详细可能越严重）
        if 10 <= len(pain_text) <= 100:
            severity += 0.1
        
        # 包含强烈负面词
        strong_negative_words = {'崩溃', '死机', '无法', '完全', '彻底'}
        words = self.preprocessor.segment(pain_text, remove_stop_words=False)
        if any(word in strong_negative_words for word in words):
            severity += 0.15
        
        return min(1.0, severity)
    
    def _extract_implicit_pain_points(self, text: str, 
                                     emotion_result: Dict) -> List[Dict]:
        """
        提取隐式痛点（没有明确问题表达但情感负面）
        
        Args:
            text: 文本内容
            emotion_result: 情感分析结果
            
        Returns:
            隐式痛点列表
        """
        pain_points = []
        
        # 提取负面情感词周围的文本
        emotions = self.emotion_analyzer.extract_emotions(text)
        negative_emotions = [e for e in emotions if e['emotion'] == 'negative']
        
        for emotion in negative_emotions:
            pain_points.append({
                'pain_point': emotion['text'],
                'type': 'other',
                'text': emotion['text'],
                'severity': abs(emotion_result['score']) * 0.7,
                'emotion_score': emotion_result['score']
            })
        
        return pain_points
    
    def _deduplicate_pain_points(self, pain_points: List[Dict]) -> List[Dict]:
        """
        去重痛点列表
        
        Args:
            pain_points: 痛点列表
            
        Returns:
            去重后的痛点列表
        """
        seen = set()
        unique_pain_points = []
        
        for pain in pain_points:
            key = pain['pain_point'].strip().lower()
            if key not in seen and len(key) > 1:
                seen.add(key)
                unique_pain_points.append(pain)
        
        return unique_pain_points
    
    def summarize_pain_points(self, pain_points: List[Dict]) -> Dict[str, any]:
        """
        汇总痛点统计
        
        Args:
            pain_points: 痛点列表
            
        Returns:
            汇总统计信息
        """
        if not pain_points:
            return {
                'total': 0,
                'by_type': {},
                'by_severity': {'high': 0, 'medium': 0, 'low': 0},
                'top_pain_points': []
            }
        
        # 按类型统计
        by_type = {}
        for pain in pain_points:
            pain_type = pain['type']
            by_type[pain_type] = by_type.get(pain_type, 0) + 1
        
        # 按严重程度统计
        by_severity = {'high': 0, 'medium': 0, 'low': 0}
        for pain in pain_points:
            severity = pain['severity']
            if severity >= 0.7:
                by_severity['high'] += 1
            elif severity >= 0.4:
                by_severity['medium'] += 1
            else:
                by_severity['low'] += 1
        
        # 按严重程度排序，取前10
        sorted_pain_points = sorted(pain_points, 
                                   key=lambda x: x['severity'], 
                                   reverse=True)
        top_pain_points = sorted_pain_points[:10]
        
        return {
            'total': len(pain_points),
            'by_type': by_type,
            'by_severity': by_severity,
            'top_pain_points': top_pain_points
        }
    
    def extract_batch(self, texts: List[str]) -> List[List[Dict]]:
        """
        批量提取痛点
        
        Args:
            texts: 文本列表
            
        Returns:
            每个文本对应的痛点列表
        """
        return [self.extract_pain_points(text) for text in texts]
