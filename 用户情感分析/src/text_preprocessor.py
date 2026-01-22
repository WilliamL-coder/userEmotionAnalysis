"""
文本预处理模块
负责清洗和标准化用户反馈文本
"""

import re
import jieba
from typing import List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TextPreprocessor:
    """文本预处理器，负责清洗和标准化文本"""
    
    # 常见无意义字符和模式
    CLEAN_PATTERNS = [
        (r'_x0000_', ''),  # Excel特殊字符
        (r'\s+', ' '),  # 多个空格合并为一个
        (r'[^\u4e00-\u9fa5a-zA-Z0-9\s，。！？、；：]', ''),  # 保留中文、英文、数字和基本标点
    ]
    
    # 停用词（可根据实际数据调整）
    STOP_WORDS = {
        '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个',
        '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好',
        '自己', '这', '那', '么', '这样', '那样', 'ok', 'okok', '好嘞', '辛苦了'
    }
    
    def __init__(self, custom_stop_words: Optional[List[str]] = None):
        """
        初始化文本预处理器
        
        Args:
            custom_stop_words: 自定义停用词列表
        """
        if custom_stop_words:
            self.STOP_WORDS.update(custom_stop_words)
        
        # 初始化jieba
        jieba.initialize()
    
    def clean_text(self, text: str) -> str:
        """
        清洗文本
        
        Args:
            text: 原始文本
            
        Returns:
            清洗后的文本
        """
        if not isinstance(text, str):
            return ''
        
        cleaned = text.strip()
        
        # 应用清理模式
        for pattern, replacement in self.CLEAN_PATTERNS:
            cleaned = re.sub(pattern, replacement, cleaned)
        
        return cleaned.strip()
    
    def segment(self, text: str, remove_stop_words: bool = True) -> List[str]:
        """
        分词
        
        Args:
            text: 文本
            remove_stop_words: 是否移除停用词
            
        Returns:
            分词结果列表
        """
        cleaned_text = self.clean_text(text)
        if not cleaned_text:
            return []
        
        # 使用jieba分词
        words = jieba.cut(cleaned_text, cut_all=False)
        words = [w.strip() for w in words if w.strip()]
        
        # 移除停用词
        if remove_stop_words:
            words = [w for w in words if w not in self.STOP_WORDS and len(w) > 1]
        
        return words
    
    def extract_key_phrases(self, text: str, min_length: int = 2, max_length: int = 6) -> List[str]:
        """
        提取关键短语（基于分词结果）
        
        Args:
            text: 文本
            min_length: 最小短语长度（词数）
            max_length: 最大短语长度（词数）
            
        Returns:
            关键短语列表
        """
        words = self.segment(text, remove_stop_words=True)
        
        if len(words) < min_length:
            return []
        
        phrases = []
        # 提取n-gram短语
        for n in range(min_length, min(max_length + 1, len(words) + 1)):
            for i in range(len(words) - n + 1):
                phrase = ''.join(words[i:i+n])
                if len(phrase) >= min_length * 2:  # 至少2个字符
                    phrases.append(phrase)
        
        return phrases
    
    def preprocess_batch(self, texts: List[str]) -> List[str]:
        """
        批量预处理文本
        
        Args:
            texts: 文本列表
            
        Returns:
            清洗后的文本列表
        """
        return [self.clean_text(text) for text in texts]
