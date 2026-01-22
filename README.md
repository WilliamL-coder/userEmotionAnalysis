# 用户情感分析项目

## 项目目标

本项目专注于从产品/服务反馈数据中系统化提取：
- **用户情感**：识别用户的情感状态（正面/负面/中性）
- **用户需求**：提取用户表达的功能、性能、体验等需求
- **用户痛点**：识别用户遇到的问题和痛点

## 设计原则

1. **可解释性优先**：使用规则和词典方法，而非复杂的黑盒模型
2. **用户中心**：分析结果直接服务于产品改进决策
3. **可验证性**：每个模块都有完整的单元测试覆盖
4. **生产就绪**：代码结构清晰，易于维护和扩展

## 项目结构

```
用户情感分析/
├── data/                          # 数据目录
│   └── 用户评论数据（某手机品牌）.xlsx
├── src/                           # 源代码模块
│   ├── __init__.py
│   ├── data_loader.py             # 数据加载模块
│   ├── text_preprocessor.py       # 文本预处理模块
│   ├── emotion_analyzer.py        # 情感分析模块
│   ├── need_extractor.py          # 需求提取模块
│   └── pain_point_extractor.py    # 痛点提取模块
├── tests/                         # 单元测试
│   ├── __init__.py
│   ├── test_data_loader.py
│   ├── test_text_preprocessor.py
│   ├── test_emotion_analyzer.py
│   ├── test_need_extractor.py
│   └── test_pain_point_extractor.py
├── output/                        # 分析结果输出目录（自动创建）
├── analyze.py                     # 主分析脚本
├── requirements.txt               # 依赖包列表
└── README.md                      # 项目说明文档
```

## 安装和设置

1. **创建虚拟环境**（推荐）：
```bash
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. **安装依赖**：
```bash
pip install -r requirements.txt
```

## 使用方法

### 基本使用

分析完整数据集：
```bash
python analyze.py
```

分析部分数据（快速测试）：
```bash
python analyze.py --sample 1000
```

指定数据文件：
```bash
python analyze.py --data path/to/your/data.xlsx
```

### 输出结果

分析完成后，结果将保存在 `output/` 目录：

- **analyzed_data.csv**: 包含原始数据和情感分析结果的完整数据
- **extracted_needs.csv**: 提取的所有用户需求
- **extracted_pain_points.csv**: 提取的所有用户痛点
- **analysis_summary.json**: 分析汇总统计信息

## 模块说明

### 1. 数据加载模块 (data_loader.py)

负责从Excel文件加载和验证数据，自动过滤空描述。

**主要功能**：
- 加载Excel数据
- 验证必需列
- 数据统计

### 2. 文本预处理模块 (text_preprocessor.py)

清洗和标准化文本，支持中文分词。

**主要功能**：
- 文本清洗（移除特殊字符、规范化空格）
- 中文分词（基于jieba）
- 停用词过滤
- 关键短语提取

### 3. 情感分析模块 (emotion_analyzer.py)

识别用户情感状态，结合SnowNLP和词典方法。

**主要功能**：
- 情感得分计算（-1到1）
- 情感分类（正面/负面/中性）
- 情感词提取
- 处理否定词和强度词

### 4. 需求提取模块 (need_extractor.py)

从用户反馈中提取明确表达的需求。

**主要功能**：
- 需求模式匹配（"希望"、"想要"、"需要"等）
- 需求类型分类（功能/性能/体验/其他）
- 需求置信度计算
- 需求汇总统计

### 5. 痛点提取模块 (pain_point_extractor.py)

识别用户遇到的问题和痛点。

**主要功能**：
- 痛点模式匹配（"无法"、"不能"、"崩溃"等）
- 痛点类型分类（bug/性能/功能性/可用性/其他）
- 痛点严重程度评估
- 隐式痛点提取（基于负面情感）

## 运行测试

运行所有测试：
```bash
pytest tests/ -v
```

运行特定模块的测试：
```bash
pytest tests/test_emotion_analyzer.py -v
```

查看测试覆盖率：
```bash
pytest tests/ --cov=src --cov-report=html
```

## 测试状态

✅ 所有模块测试通过（47个测试用例）

- ✅ 数据加载模块：6个测试
- ✅ 文本预处理模块：10个测试
- ✅ 情感分析模块：9个测试
- ✅ 需求提取模块：11个测试
- ✅ 痛点提取模块：11个测试

## 扩展建议

1. **词典扩展**：根据实际数据调整情感词典、需求关键词、痛点关键词
2. **规则优化**：根据分析结果优化正则表达式模式
3. **可视化**：添加数据可视化功能（情感分布图、需求词云等）
4. **性能优化**：对于大数据集，考虑并行处理或批处理优化

## 技术栈

- Python 3.7+
- pandas: 数据处理
- jieba: 中文分词
- snownlp: 中文情感分析
- pytest: 单元测试框架

## 许可证

本项目仅供学习和研究使用。
