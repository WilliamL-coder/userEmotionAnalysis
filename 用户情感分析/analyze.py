"""
主分析脚本
整合所有模块，对用户反馈数据进行全面分析
"""

import pandas as pd
import json
from pathlib import Path
from datetime import datetime
import logging

from src.data_loader import DataLoader
from src.text_preprocessor import TextPreprocessor
from src.emotion_analyzer import EmotionAnalyzer
from src.need_extractor import NeedExtractor
from src.pain_point_extractor import PainPointExtractor

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class UserFeedbackAnalyzer:
    """用户反馈分析器，整合所有分析模块"""
    
    def __init__(self, data_file: str):
        """
        初始化分析器
        
        Args:
            data_file: 数据文件路径
        """
        self.data_file = data_file
        self.data_loader = DataLoader(data_file)
        self.preprocessor = TextPreprocessor()
        self.emotion_analyzer = EmotionAnalyzer(self.preprocessor)
        self.need_extractor = NeedExtractor(self.preprocessor)
        self.pain_point_extractor = PainPointExtractor(
            self.preprocessor, 
            self.emotion_analyzer
        )
        
        self.results = {}
    
    def analyze(self, sample_size: int = None):
        """
        执行完整分析
        
        Args:
            sample_size: 如果指定，只分析前N条记录（用于快速测试）
        """
        logger.info("=" * 60)
        logger.info("开始用户反馈分析")
        logger.info("=" * 60)
        
        # 1. 加载数据
        logger.info("\n[1/5] 加载数据...")
        data = self.data_loader.load()
        stats = self.data_loader.get_stats()
        logger.info(f"数据统计: {stats}")
        
        # 如果指定了样本大小，只分析部分数据
        if sample_size and sample_size < len(data):
            logger.info(f"使用样本大小: {sample_size}")
            data = data.head(sample_size)
        
        # 2. 情感分析
        logger.info("\n[2/5] 执行情感分析...")
        emotion_results = self.emotion_analyzer.analyze_batch(data['描述'].tolist())
        data['情感得分'] = [r['score'] for r in emotion_results]
        data['情感类别'] = [r['sentiment'] for r in emotion_results]
        data['情感置信度'] = [r['confidence'] for r in emotion_results]
        
        # 统计情感分布
        emotion_dist = pd.Series([r['sentiment'] for r in emotion_results]).value_counts()
        logger.info(f"情感分布:\n{emotion_dist}")
        
        # 3. 需求提取
        logger.info("\n[3/5] 提取用户需求...")
        all_needs = []
        for idx, text in enumerate(data['描述']):
            needs = self.need_extractor.extract_needs(text)
            all_needs.extend([{**need, 'record_id': idx} for need in needs])
        
        needs_summary = self.need_extractor.summarize_needs(all_needs)
        logger.info(f"提取到 {needs_summary['total']} 个需求")
        logger.info(f"需求类型分布: {needs_summary['by_type']}")
        
        # 4. 痛点提取
        logger.info("\n[4/5] 提取用户痛点...")
        all_pain_points = []
        for idx, text in enumerate(data['描述']):
            pain_points = self.pain_point_extractor.extract_pain_points(text)
            all_pain_points.extend([{**pain, 'record_id': idx} for pain in pain_points])
        
        pain_points_summary = self.pain_point_extractor.summarize_pain_points(all_pain_points)
        logger.info(f"提取到 {pain_points_summary['total']} 个痛点")
        logger.info(f"痛点类型分布: {pain_points_summary['by_type']}")
        logger.info(f"痛点严重程度分布: {pain_points_summary['by_severity']}")
        
        # 5. 保存结果
        logger.info("\n[5/5] 保存分析结果...")
        self.results = {
            'data_stats': stats,
            'emotion_analysis': {
                'distribution': emotion_dist.to_dict(),
                'average_score': data['情感得分'].mean(),
                'average_confidence': data['情感置信度'].mean()
            },
            'needs_analysis': needs_summary,
            'pain_points_analysis': pain_points_summary,
            'analysis_date': datetime.now().isoformat(),
            'total_records_analyzed': len(data)
        }
        
        # 保存详细结果到CSV
        output_dir = Path('output')
        output_dir.mkdir(exist_ok=True)
        
        # 保存带分析结果的数据
        data.to_csv(output_dir / 'analyzed_data.csv', index=False, encoding='utf-8-sig')
        logger.info(f"已保存分析数据到: {output_dir / 'analyzed_data.csv'}")
        
        # 保存需求列表
        if all_needs:
            needs_df = pd.DataFrame(all_needs)
            needs_df.to_csv(output_dir / 'extracted_needs.csv', index=False, encoding='utf-8-sig')
            logger.info(f"已保存需求列表到: {output_dir / 'extracted_needs.csv'}")
        
        # 保存痛点列表
        if all_pain_points:
            pain_points_df = pd.DataFrame(all_pain_points)
            pain_points_df.to_csv(output_dir / 'extracted_pain_points.csv', index=False, encoding='utf-8-sig')
            logger.info(f"已保存痛点列表到: {output_dir / 'extracted_pain_points.csv'}")
        
        # 保存汇总结果到JSON
        with open(output_dir / 'analysis_summary.json', 'w', encoding='utf-8') as f:
            json.dump(self.results, f, ensure_ascii=False, indent=2)
        logger.info(f"已保存分析汇总到: {output_dir / 'analysis_summary.json'}")
        
        logger.info("\n" + "=" * 60)
        logger.info("分析完成！")
        logger.info("=" * 60)
        
        return self.results
    
    def print_summary(self):
        """打印分析摘要"""
        if not self.results:
            logger.warning("尚未执行分析，请先调用 analyze() 方法")
            return
        
        print("\n" + "=" * 60)
        print("分析摘要")
        print("=" * 60)
        
        print(f"\n总记录数: {self.results['total_records_analyzed']}")
        print(f"分析时间: {self.results['analysis_date']}")
        
        print("\n【情感分析】")
        emotion = self.results['emotion_analysis']
        print(f"  平均情感得分: {emotion['average_score']:.3f}")
        print(f"  平均置信度: {emotion['average_confidence']:.3f}")
        print("  情感分布:")
        for sentiment, count in emotion['distribution'].items():
            print(f"    {sentiment}: {count}")
        
        print("\n【需求分析】")
        needs = self.results['needs_analysis']
        print(f"  总需求数: {needs['total']}")
        print("  需求类型分布:")
        for need_type, count in needs['by_type'].items():
            print(f"    {need_type}: {count}")
        if needs['top_needs']:
            print("  前5个高频需求:")
            for i, need in enumerate(needs['top_needs'][:5], 1):
                print(f"    {i}. {need['need']} (置信度: {need['confidence']:.2f})")
        
        print("\n【痛点分析】")
        pain_points = self.results['pain_points_analysis']
        print(f"  总痛点数: {pain_points['total']}")
        print("  痛点类型分布:")
        for pain_type, count in pain_points['by_type'].items():
            print(f"    {pain_type}: {count}")
        print("  严重程度分布:")
        for severity, count in pain_points['by_severity'].items():
            print(f"    {severity}: {count}")
        if pain_points['top_pain_points']:
            print("  前5个最严重痛点:")
            for i, pain in enumerate(pain_points['top_pain_points'][:5], 1):
                print(f"    {i}. {pain['pain_point']} (严重程度: {pain['severity']:.2f})")
        
        print("\n" + "=" * 60)


def main():
    """主函数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='用户反馈情感分析工具')
    parser.add_argument('--data', type=str, 
                       default='data/用户评论数据（某手机品牌）.xlsx',
                       help='数据文件路径')
    parser.add_argument('--sample', type=int, default=None,
                       help='样本大小（用于快速测试，不指定则分析全部数据）')
    
    args = parser.parse_args()
    
    # 创建分析器并执行分析
    analyzer = UserFeedbackAnalyzer(args.data)
    analyzer.analyze(sample_size=args.sample)
    analyzer.print_summary()


if __name__ == '__main__':
    main()
