# 论文标签增强脚本使用说明

这个项目现在包含了完整的AI驱动的论文标签增强功能，可以自动分析和改进fuzzing研究论文的标签准确性。

## 功能特点

### 1. 增强的标签提取 (`sample_label.py`)
- **智能标签识别**: 使用Ollama模型自动从论文摘要中提取相关标签
- **多维度分类**: 考虑fuzzing类型、应用领域、技术、实现语言等多个维度
- **批量处理**: 支持处理单个摘要或文件中的多个摘要
- **多种输出格式**: 支持JSON和CSV格式输出

### 2. 项目数据增强 (`update_paper_tags.py`)
- **自动标签更新**: 自动读取和更新项目中的`fuzzingData.ts`文件
- **智能标签映射**: 将AI提取的标签智能映射到现有的字段结构
- **增量处理**: 支持从指定位置开始处理，便于长时间任务的断点续传
- **数据完整性**: 保持原有数据结构不变，只增强标签内容

## 使用方法

### 1. 基本标签提取

```bash
# 提取单个摘要的标签
python sample_label.py --abstract "你的论文摘要文本"

# 处理文件中的多个摘要
python sample_label.py --file abstracts.txt --output tags.json

# 输出CSV格式
python sample_label.py --file abstracts.txt --output tags.csv --format csv
```

### 2. 项目数据增强

```bash
# 测试模式：只处理3篇论文
python update_paper_tags.py --limit 3 --papers-only

# 从第10篇论文开始处理5篇
python update_paper_tags.py --start-index 10 --limit 5 --papers-only

# 处理所有论文（谨慎使用，耗时较长）
python update_paper_tags.py --papers-only

# 指定输出文件
python update_paper_tags.py --papers-only --output data/fuzzingData_enhanced.ts

# 使用不同的Ollama模型
python update_paper_tags.py --model llama3:8b --papers-only
```

### 3. 完整流程示例

```bash
# 1. 先测试少量论文
python update_paper_tags.py --limit 5 --papers-only --output data/test_enhanced.ts

# 2. 验证结果
cat data/test_enhanced.ts | head -50

# 3. 处理更多论文
python update_paper_tags.py --limit 100 --papers-only --output data/batch_enhanced.ts

# 4. 完整处理（在确认一切正常后）
python update_paper_tags.py --papers-only --output data/fuzzingData_enhanced.ts
```

## 标签增强原理

### 标签分类系统
脚本会将AI提取的标签智能分类到以下字段：

- **category**: fuzzing类型（如mutation-based, coverage-guided, grammar-based等）
- **domain**: 应用领域（如binary-analysis, web, kernel, network等）
- **technique**: 技术方法（如instrumentation, symbolic-execution, machine-learning等）
- **language**: 实现语言（如C, C++, Python, Java等）

### 智能关键词匹配
脚本使用预定义的关键词映射来确保标签分类的准确性：

```python
category_keywords = {
    'mutation-based': ['mutation', 'mutation-based'],
    'coverage-guided': ['coverage', 'coverage-guided'],
    'grammar-based': ['grammar', 'grammar-based'],
    # ... 更多映射
}
```

## 参数说明

### `sample_label.py` 参数
- `--abstract`: 单个摘要文本
- `--file`: 包含摘要的文件（每行一个摘要）
- `--output`: 输出文件路径
- `--format`: 输出格式（json/csv）
- `--max-tags`: 最大标签数量（默认8个）
- `--model`: Ollama模型名称（默认gemma3n:e2b）

### `update_paper_tags.py` 参数
- `--input`: 输入文件路径（默认data/fuzzingData.ts）
- `--output`: 输出文件路径（默认data/fuzzingData_enhanced.ts）
- `--limit`: 限制处理论文数量（用于测试）
- `--start-index`: 开始处理的索引（用于断点续传）
- `--model`: Ollama模型名称（默认gemma3n:e2b）
- `--papers-only`: 只处理论文，跳过工具

## 预期效果

### 处理前
```typescript
{
  id: "2025_basfuzz-fuzz-testing-based-on-",
  name: "BaSFuzz: Fuzz testing based on difference analysis for seed bytes",
  type: "Paper",
  category: ["mutation-based"],
  domain: ["binary-analysis"],
  technique: ["grammar-based"],
  language: ["C", "C++"],
  // ...
}
```

### 处理后
```typescript
{
  id: "2025_basfuzz-fuzz-testing-based-on-",
  name: "BaSFuzz: Fuzz testing based on difference analysis for seed bytes",
  type: "Paper",
  category: ["mutation-based", "coverage-guided"],
  domain: ["binary-analysis"],
  technique: ["grammar-based", "instrumentation", "Fuzzing", "Seed Bytes"],
  language: ["C", "C++"],
  // ...
}
```

## 注意事项

1. **备份**: 脚本会自动创建备份，但建议在进行大规模处理前手动备份
2. **性能**: 处理大量论文需要较长时间，建议分批进行
3. **模型依赖**: 需要Ollama服务运行并安装相应的模型
4. **质量检查**: 处理完成后建议人工检查部分结果
5. **网络**: AI处理需要网络连接到Ollama服务

## 故障排除

### 常见问题
1. **Ollama连接失败**: 确保Ollama服务正在运行
2. **模型不存在**: 使用`ollama pull`命令安装所需模型
3. **内存不足**: 减少并发处理数量或使用更小的模型
4. **解析错误**: 检查输入文件格式是否正确

### 调试模式
如果遇到问题，可以临时添加调试输出：
```bash
# 在脚本中添加详细日志，然后重新运行
python update_paper_tags.py --limit 1 --papers-only
```

这个增强系统将显著提高论文标签的准确性和完整性，为用户提供更好的fuzzing研究资源发现体验。