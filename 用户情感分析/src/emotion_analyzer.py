"""
情感分析模块
专注于识别和分类用户情感
使用可解释的规则和词典方法
"""

from snownlp import SnowNLP
from typing import Dict, List, Optional, Tuple
import logging
import re

from src.text_preprocessor import TextPreprocessor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmotionAnalyzer:
    """情感分析器，识别用户情感状态"""
    
    # 情感词典（可根据实际数据扩展）
    POSITIVE_WORDS = {
        '好', '棒', '赞', '满意', '喜欢', '不错', '优秀', '完美', '流畅', '快',
        '方便', '好用', '推荐', '值得', '惊喜', '超值', '给力', '完美'
    }
    
    NEGATIVE_WORDS = {
        '差', '坏', '烂', '慢', '卡', '死机', '崩溃', '问题', '故障', '错误',
        '无法', '不能', '不行', '失败', '失望', '糟糕', '垃圾', '后悔',
        '投诉', '不满', '愤怒', '生气', '烦', '讨厌'
    }
    
    # 情感强度词
    INTENSITY_WORDS = {
        '非常': 2.0, '特别': 2.0, '极其': 2.5, '超级': 2.0, '十分': 1.8,
        '很': 1.5, '太': 1.5, '比较': 0.8, '有点': 0.6, '稍微': 0.5
    }
    
    # 否定词
    NEGATION_WORDS = {'不', '没', '无', '非', '未', '别', '莫'}
    
    def __init__(self, preprocessor: Optional[TextPreprocessor] = None):
        """
        初始化情感分析器
        
        Args:
            preprocessor: 文本预处理器实例
        """
        self.preprocessor = preprocessor or TextPreprocessor()
    
    def analyze_sentiment(self, text: str) -> Dict[str, float]:
        """
        分析文本情感
        
        Args:
            text: 文本内容
            
        Returns:
            包含情感得分和类别的字典
            {
                'score': 情感得分 (-1到1，负数为负面，正数为正面),
                'sentiment': 'positive'/'negative'/'neutral',
                'confidence': 置信度 (0到1)
            }
        """
        if not text or not text.strip():
            return {
                'score': 0.0,
                'sentiment': 'neutral',
                'confidence': 0.0
            }
        
        # 使用SnowNLP进行基础情感分析
        s = SnowNLP(text)
        snow_score = s.sentiments
        
        # 使用词典方法进行补充分析
        dict_score = self._dict_based_analysis(text)
        
        # 综合两种方法（加权平均）
        final_score = 0.6 * snow_score + 0.4 * dict_score
        
        # 归一化到-1到1范围
        normalized_score = (final_score - 0.5) * 2
        
        # 确定情感类别
        if normalized_score > 0.2:
            sentiment = 'positive'
        elif normalized_score < -0.2:
            sentiment = 'negative'
        else:
            sentiment = 'neutral'
        
        # 计算置信度（基于得分与中点的距离）
        confidence = abs(normalized_score)
        
        return {
            'score': round(normalized_score, 3),
            'sentiment': sentiment,
            'confidence': round(confidence, 3)
        }
    
    def _dict_based_analysis(self, text: str) -> float:
        """
        基于词典的情感分析
        
        Args:
            text: 文本内容
            
        Returns:
            情感得分 (0到1)
        """
        words = self.preprocessor.segment(text, remove_stop_words=False)
        if not words:
            return 0.5  # 中性
        
        positive_count = 0
        negative_count = 0
        intensity_multiplier = 1.0
        
        for i, word in enumerate(words):
            # 检查强度词
            if word in self.INTENSITY_WORDS:
                intensity_multiplier = self.INTENSITY_WORDS[word]
                continue
            
            # 检查否定词
            is_negated = False
            if i > 0 and words[i-1] in self.NEGATION_WORDS:
                is_negated = True
            
            # 检查正面词
            if word in self.POSITIVE_WORDS:
                if is_negated:
                    negative_count += 1 * intensity_multiplier
                else:
                    positive_count += 1 * intensity_multiplier
                intensity_multiplier = 1.0
                continue
            
            # 检查负面词
            if word in self.NEGATIVE_WORDS:
                if is_negated:
                    positive_count += 1 * intensity_multiplier
                else:
                    negative_count += 1 * intensity_multiplier
                intensity_multiplier = 1.0
                continue
        
        # 计算得分
        total = positive_count + negative_count
        if total == 0:
            return 0.5
        
        score = positive_count / total
        return score
    
    def extract_emotions(self, text: str) -> List[Dict[str, any]]:
        """
        提取具体的情感表达
        
        Args:
            text: 文本内容
            
        Returns:
            情感表达列表，每个元素包含：
            {
                'emotion': 情感类型,
                'text': 相关文本片段,
                'intensity': 强度
            }
        """
        emotions = []
        words = self.preprocessor.segment(text, remove_stop_words=False)
        
        for i, word in enumerate(words):
            emotion_type = None
            intensity = 1.0
            
            # 检查强度词
            if word in self.INTENSITY_WORDS:
                intensity = self.INTENSITY_WORDS[word]
                continue
            
            # 检查是否为情感词
            if word in self.POSITIVE_WORDS:
                emotion_type = 'positive'
            elif word in self.NEGATIVE_WORDS:
                emotion_type = 'negative'
            
            if emotion_type:
                # 提取上下文（前后各2个词）
                start = max(0, i - 2)
                end = min(len(words), i + 3)
                context = ''.join(words[start:end])
                
                emotions.append({
                    'emotion': emotion_type,
                    'text': context,
                    'intensity': intensity
                })
        
        return emotions
    
    def analyze_batch(self, texts: List[str]) -> List[Dict[str, any]]:
        """
        批量分析情感
        
        Args:
            texts: 文本列表
            
        Returns:
            情感分析结果列表
        """
        return [self.analyze_sentiment(text) for text in texts]
