#!/usr/bin/env python3
"""
快速验证增强效果的脚本
"""

import re
import json
from collections import Counter

def parse_simple_data(file_path):
    """简单的数据解析，用于快速验证"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取论文数据
    papers = []
    pattern = r'type: "Paper",.*?description: ".*?"'
    matches = re.findall(pattern, content, re.DOTALL)
    
    for match in matches:
        paper = {}
        lines = match.strip().split('\n')
        for line in lines:
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip()
                value = value.strip().rstrip(',')
                
                if key in ['category', 'domain', 'technique', 'language']:
                    # 解析数组
                    if value.startswith('[') and value.endswith(']'):
                        array_content = value[1:-1].strip()
                        if array_content:
                            paper[key] = [item.strip().strip('"') for item in array_content.split(',')]
                        else:
                            paper[key] = []
                    else:
                        paper[key] = []
        
        if paper:
            papers.append(paper)
    
    return papers

def analyze_enhancement(papers):
    """分析增强效果"""
    print("=== 论文标签增强效果分析 ===")
    print(f"分析论文数量: {len(papers)}")
    print()
    
    # 分析每个字段
    for field in ['category', 'domain', 'technique', 'language']:
        print(f"=== {field.upper()} 增强效果 ===")
        
        all_tags = []
        tag_counts = []
        
        for paper in papers:
            tags = paper.get(field, [])
            if isinstance(tags, list):
                all_tags.extend(tags)
                tag_counts.append(len(tags))
        
        # 统计标签
        unique_tags = set(all_tags)
        avg_tags = sum(tag_counts) / len(papers) if papers else 0
        
        print(f"总标签数: {len(all_tags)}")
        print(f"唯一标签数: {len(unique_tags)}")
        print(f"平均每篇论文标签数: {avg_tags:.2f}")
        
        # 显示标签分布
        tag_counter = Counter(all_tags)
        print("标签分布:")
        for tag, count in tag_counter.most_common(10):
            percentage = (count / len(papers)) * 100
            print(f"  {tag}: {count} ({percentage:.1f}%)")
        print()
    
    # 显示一些具体的增强例子
    print("=== 增强效果样例 ===")
    for i, paper in enumerate(papers[:3]):
        print(f"论文 {i+1}:")
        print(f"  Category: {paper.get('category', [])}")
        print(f"  Domain: {paper.get('domain', [])}")
        print(f"  Technique: {paper.get('technique', [])}")
        print(f"  Language: {paper.get('language', [])}")
        print()

def main():
    """主函数"""
    try:
        papers = parse_simple_data('data/test_batch.ts')
        analyze_enhancement(papers)
        
        print("✓ 增强效果验证完成")
        print()
        print("建议下一步:")
        print("1. 如果效果满意，运行更大批次的处理")
        print("2. python update_paper_tags.py --limit 100 --papers-only --output data/batch_medium.ts")
        print("3. 或者使用完整的批量脚本: python batch_fix_tags.py")
        
    except Exception as e:
        print(f"验证失败: {e}")

if __name__ == "__main__":
    main()