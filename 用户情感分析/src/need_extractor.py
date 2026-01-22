"""
需求提取模块
从用户反馈中识别和提取用户需求
"""

import re
from typing import List, Dict, Set, Optional
import logging

from src.text_preprocessor import TextPreprocessor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class NeedExtractor:
    """需求提取器，识别用户需求"""
    
    # 需求表达模式（匹配到句号、逗号、换行或文本结尾）
    NEED_PATTERNS = [
        r'希望([^，。！？\n]+)',
        r'想要([^，。！？\n]+)',
        r'需要([^，。！？\n]+)',
        r'应该([^，。！？\n]+)',
        r'建议([^，。！？\n]+)',
        r'期待([^，。！？\n]+)',
        r'最好([^，。！？\n]+)',
        r'能否([^，。！？\n]+)',
        r'可以([^，。！？\n]+)吗',
        r'能不能([^，。！？\n]+)',
        r'要是([^，。！？\n]+)就好了',
        r'如果([^，。！？\n]+)就好了',
    ]
    
    # 功能需求关键词（移除"系统"等通用词，避免误分类）
    FUNCTION_KEYWORDS = {
        '功能', '应用', '软件', '程序', '设置', '界面', '操作',
        '添加', '删除', '修改', '更新', '升级', '安装', '卸载'
    }
    
    # 性能需求关键词
    PERFORMANCE_KEYWORDS = {
        '速度', '快', '慢', '流畅', '卡', '延迟', '响应', '性能',
        '内存', '存储', '电池', '续航', '耗电'
    }
    
    # 体验需求关键词
    EXPERIENCE_KEYWORDS = {
        '体验', '使用', '方便', '简单', '易用', '舒适', '美观',
        '设计', '外观', '手感', '屏幕', '显示'
    }
    
    def __init__(self, preprocessor: Optional[TextPreprocessor] = None):
        """
        初始化需求提取器
        
        Args:
            preprocessor: 文本预处理器实例
        """
        self.preprocessor = preprocessor or TextPreprocessor()
        # 编译正则表达式
        self.compiled_patterns = [re.compile(pattern) for pattern in self.NEED_PATTERNS]
    
    def extract_needs(self, text: str) -> List[Dict[str, any]]:
        """
        提取用户需求
        
        Args:
            text: 文本内容
            
        Returns:
            需求列表，每个元素包含：
            {
                'need': 需求内容,
                'type': 需求类型 ('function'/'performance'/'experience'/'other'),
                'text': 原始文本片段,
                'confidence': 置信度
            }
        """
        if not text or not text.strip():
            return []
        
        needs = []
        cleaned_text = self.preprocessor.clean_text(text)
        
        # 使用模式匹配提取需求
        for pattern in self.compiled_patterns:
            matches = pattern.finditer(cleaned_text)
            for match in matches:
                need_text = match.group(1) if match.lastindex else match.group(0)
                need_text = need_text.strip()
                
                if len(need_text) < 2:  # 太短的需求忽略
                    continue
                
                # 确定需求类型
                need_type = self._classify_need_type(need_text)
                
                # 计算置信度
                confidence = self._calculate_confidence(need_text, need_type)
                
                needs.append({
                    'need': need_text,
                    'type': need_type,
                    'text': match.group(0),
                    'confidence': confidence
                })
        
        # 去重（基于需求内容）
        unique_needs = self._deduplicate_needs(needs)
        
        return unique_needs
    
    def _classify_need_type(self, need_text: str) -> str:
        """
        分类需求类型
        
        Args:
            need_text: 需求文本
            
        Returns:
            需求类型
        """
        # 分类时不过滤单字词，因为"快"、"慢"等单字词很重要
        words = self.preprocessor.segment(need_text, remove_stop_words=False)
        # 只移除停用词，但保留单字词
        words = [w for w in words if w not in self.preprocessor.STOP_WORDS]
        word_set = set(words)
        
        # 优先检查性能需求（因为"系统"等词可能在功能关键词中，但性能需求更具体）
        if word_set & self.PERFORMANCE_KEYWORDS:
            return 'performance'
        
        # 检查体验需求
        if word_set & self.EXPERIENCE_KEYWORDS:
            return 'experience'
        
        # 检查功能需求
        if word_set & self.FUNCTION_KEYWORDS:
            return 'function'
        
        return 'other'
    
    def _calculate_confidence(self, need_text: str, need_type: str) -> float:
        """
        计算需求提取的置信度
        
        Args:
            need_text: 需求文本
            need_type: 需求类型
            
        Returns:
            置信度 (0到1)
        """
        confidence = 0.5  # 基础置信度
        
        # 长度影响
        if 5 <= len(need_text) <= 50:
            confidence += 0.2
        elif len(need_text) > 50:
            confidence += 0.1
        
        # 类型明确性影响
        if need_type != 'other':
            confidence += 0.2
        
        # 包含关键词影响
        words = self.preprocessor.segment(need_text, remove_stop_words=True)
        if len(words) >= 3:
            confidence += 0.1
        
        return min(1.0, confidence)
    
    def _deduplicate_needs(self, needs: List[Dict]) -> List[Dict]:
        """
        去重需求列表
        
        Args:
            needs: 需求列表
            
        Returns:
            去重后的需求列表
        """
        seen = set()
        unique_needs = []
        
        for need in needs:
            # 使用需求内容的简化版本作为去重键
            key = need['need'].strip().lower()
            if key not in seen and len(key) > 1:
                seen.add(key)
                unique_needs.append(need)
        
        return unique_needs
    
    def summarize_needs(self, needs: List[Dict]) -> Dict[str, any]:
        """
        汇总需求统计
        
        Args:
            needs: 需求列表
            
        Returns:
            汇总统计信息
        """
        if not needs:
            return {
                'total': 0,
                'by_type': {},
                'top_needs': []
            }
        
        # 按类型统计
        by_type = {}
        for need in needs:
            need_type = need['type']
            by_type[need_type] = by_type.get(need_type, 0) + 1
        
        # 按置信度排序，取前10
        sorted_needs = sorted(needs, key=lambda x: x['confidence'], reverse=True)
        top_needs = sorted_needs[:10]
        
        return {
            'total': len(needs),
            'by_type': by_type,
            'top_needs': top_needs
        }
    
    def extract_batch(self, texts: List[str]) -> List[List[Dict]]:
        """
        批量提取需求
        
        Args:
            texts: 文本列表
            
        Returns:
            每个文本对应的需求列表
        """
        return [self.extract_needs(text) for text in texts]
