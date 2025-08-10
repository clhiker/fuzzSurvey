#!/usr/bin/env python3
import re
import json
from collections import Counter, defaultdict

def parse_fuzzing_data(file_path):
    """Parse the fuzzingData.ts file and extract all items"""
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract the fuzzingData array using regex
    pattern = r'export const fuzzingData: FuzzingItem\[\] = (\[.*?\]);'
    match = re.search(pattern, content, re.DOTALL)
    
    if not match:
        raise ValueError("Could not find fuzzingData array in the file")
    
    data_str = match.group(1)
    
    # Manual parsing approach
    data = []
    items = data_str.split('},\n  {')
    
    for i, item in enumerate(items):
        if i == 0:
            item = item[2:]  # Remove opening '[{'
        if i == len(items) - 1:
            item = item[:-2]  # Remove closing '}]'
        
        paper = {}
        for line in item.split('\n'):
            line = line.strip()
            if line and ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().strip('"')
                value = value.strip().rstrip(',')
                
                if key == 'id' or key == 'name' or key == 'type' or key == 'source' or key == 'link' or key == 'description':
                    paper[key] = value.strip('"').strip()
                elif key == 'year':
                    try:
                        paper[key] = int(value)
                    except:
                        paper[key] = 0
                elif key == 'openSource':
                    paper[key] = value == 'true'
                elif key in ['category', 'domain', 'technique', 'language']:
                    # Parse arrays
                    array_str = value.strip()
                    if array_str.startswith('[') and array_str.endswith(']'):
                        array_content = array_str[1:-1].strip()
                        if array_content:
                            paper[key] = [item.strip().strip('"').strip() for item in array_content.split(',')]
                        else:
                            paper[key] = []
                    else:
                        paper[key] = []
        
        if paper:
            data.append(paper)
    
    return data

def analyze_tag_quality(data):
    """Analyze the quality and distribution of tags"""
    
    papers = [item for item in data if item.get('type') == 'Paper']
    tools = [item for item in data if item.get('type') == 'Tool']
    
    print("=== 数据集基本信息 ===")
    print(f"总项目数: {len(data)}")
    print(f"论文数量: {len(papers)}")
    print(f"工具数量: {len(tools)}")
    print()
    
    # 分析各类标签
    tag_types = ['category', 'domain', 'technique', 'language']
    
    for tag_type in tag_types:
        print(f"=== {tag_type.upper()} 标签分析 ===")
        
        # 收集所有标签
        all_tags = []
        tag_counts_per_item = []
        
        for item in papers:
            tags = item.get(tag_type, [])
            if isinstance(tags, list):
                all_tags.extend(tags)
                tag_counts_per_item.append(len(tags))
        
        # 统计标签分布
        tag_counter = Counter(all_tags)
        total_unique_tags = len(tag_counter)
        
        print(f"总标签数: {len(all_tags)}")
        print(f"唯一标签数: {total_unique_tags}")
        print(f"平均每篇论文标签数: {sum(tag_counts_per_item) / len(papers):.2f}")
        
        # 显示前20个最常见的标签
        print(f"前20个最常见的标签:")
        for tag, count in tag_counter.most_common(20):
            percentage = (count / len(papers)) * 100
            print(f"  {tag}: {count} ({percentage:.1f}%)")
        print()
        
        # 分析潜在问题
        print("潜在问题:")
        problem_tags = []
        
        for tag, count in tag_counter.items():
            # 标签名称格式问题
            if '_' in tag:
                problem_tags.append(f"下划线: {tag}")
            if tag != tag.title() and any(c.isupper() for c in tag):
                problem_tags.append(f"大小写不一致: {tag}")
            if len(tag) < 2:
                problem_tags.append(f"标签过短: {tag}")
            if tag.isdigit():
                problem_tags.append(f"纯数字标签: {tag}")
        
        # 检查是否有明显错误的分类
        if tag_type == 'category':
            invalid_categories = ['binary-analysis', 'web', 'kernel']  # 这些应该是domain
            for tag in invalid_categories:
                if tag in tag_counter:
                    problem_tags.append(f"错误分类(应该是domain): {tag}")
        
        if tag_type == 'domain':
            invalid_domains = ['mutation-based', 'coverage-guided', 'grammar-based']  # 这些应该是category
            for tag in invalid_domains:
                if tag in tag_counter:
                    problem_tags.append(f"错误分类(应该是category): {tag}")
        
        if problem_tags:
            print("发现的问题标签:")
            for problem in problem_tags[:10]:  # 只显示前10个
                print(f"  - {problem}")
        else:
            print("未发现明显的格式问题")
        print()
    
    # 分析标签缺失情况
    print("=== 标签缺失分析 ===")
    
    missing_tags = defaultdict(list)
    
    for i, item in enumerate(papers):
        for tag_type in tag_types:
            tags = item.get(tag_type, [])
            if not isinstance(tags, list) or len(tags) == 0:
                missing_tags[tag_type].append(item['id'])
    
    print("缺失标签的统计:")
    for tag_type, item_ids in missing_tags.items():
        count = len(item_ids)
        percentage = (count / len(papers)) * 100
        print(f"{tag_type}: {count} 篇论文缺失 ({percentage:.1f}%)")
    
    print()
    
    # 显示一些具体的缺失标签的论文例子
    if missing_tags:
        print("缺失标签的论文样例:")
        for tag_type, item_ids in list(missing_tags.items())[:2]:  # 只显示前两个类型
            if item_ids:
                item_id = item_ids[0]
                paper = next((p for p in papers if p['id'] == item_id), None)
                if paper:
                    print(f"  {tag_type}缺失: {paper['name']} (ID: {paper['id']})")
    
    print()
    
    # 显示一些完整的论文例子
    print("=== 完整标签的论文样例 ===")
    complete_papers = []
    for paper in papers:
        has_all_tags = all(len(paper.get(tag_type, [])) > 0 for tag_type in tag_types)
        if has_all_tags:
            complete_papers.append(paper)
    
    if complete_papers:
        for i, paper in enumerate(complete_papers[:3]):  # 显示前3个完整论文
            print(f"论文 {i+1}:")
            print(f"  名称: {paper['name']}")
            print(f"  Category: {paper.get('category', [])}")
            print(f"  Domain: {paper.get('domain', [])}")
            print(f"  Technique: {paper.get('technique', [])}")
            print(f"  Language: {paper.get('language', [])}")
            print()
    else:
        print("没有找到所有标签都完整的论文")

def main():
    """Main function"""
    print("开始分析论文标签质量...")
    print()
    
    try:
        data = parse_fuzzing_data('data/fuzzingData.ts')
        analyze_tag_quality(data)
        
        print("=== 分析完成 ===")
        print("如果发现问题，建议使用AI增强脚本: python update_paper_tags.py --limit 10 --papers-only")
        
    except Exception as e:
        print(f"分析过程中出现错误: {e}")
        print("请检查数据文件格式是否正确")

if __name__ == "__main__":
    main()