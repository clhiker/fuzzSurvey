#!/usr/bin/env python3
"""
分析现有数据标签的准确性和分布问题
"""

import re
from collections import Counter

def analyze_current_tags():
    """分析当前数据中的标签分布"""
    print("=== 分析现有标签分布 ===")
    
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取所有标签类型
    categories = re.findall(r'category:\s*\[([^\]]+)\]', content)
    domains = re.findall(r'domain:\s*\[([^\]]+)\]', content)
    techniques = re.findall(r'technique:\s*\[([^\]]+)\]', content)
    
    category_counter = Counter()
    domain_counter = Counter()
    technique_counter = Counter()
    
    # 统计categories
    for cat_str in categories:
        cats = [cat.strip().strip('\"') for cat in cat_str.split(',') if cat.strip()]
        category_counter.update(cats)
    
    # 统计domains
    for dom_str in domains:
        doms = [dom.strip().strip('\"') for dom in dom_str.split(',') if dom.strip()]
        domain_counter.update(doms)
    
    # 统计techniques
    for tech_str in techniques:
        techs = [tech.strip().strip('\"') for tech in tech_str.split(',') if tech.strip()]
        technique_counter.update(techs)
    
    print("Category标签分布 (前20):")
    for cat, count in category_counter.most_common(20):
        print(f"  {cat}: {count}")
    
    print(f"\nDomain标签分布 (前20):")
    for dom, count in domain_counter.most_common(20):
        print(f"  {dom}: {count}")
    
    print(f"\nTechnique标签分布 (前20):")
    for tech, count in technique_counter.most_common(20):
        print(f"  {tech}: {count}")
    
    print(f"\n总统计:")
    print(f"  Category类型数: {len(category_counter)}")
    print(f"  Domain类型数: {len(domain_counter)}")
    print(f"  Technique类型数: {len(technique_counter)}")
    
    # 分析问题
    print(f"\n=== 问题分析 ===")
    total_papers = len(re.findall(r'type:\s*"Paper"', content))
    print(f"论文总数: {total_papers}")
    
    mutation_count = category_counter.get('mutation-based', 0)
    print(f"'mutation-based'标签数量: {mutation_count} ({mutation_count/total_papers*100:.1f}%)")
    
    if mutation_count > total_papers * 0.8:
        print("⚠️  警告: 过多论文被标记为'mutation-based'，可能存在标签泛滥问题")
    
    return category_counter, domain_counter, technique_counter

def find_blockchain_papers():
    """查找blockchain相关的论文"""
    print("\n=== 查找blockchain相关论文 ===")
    
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 分割数据块
    paper_blocks = re.findall(r'\{[^}]*"type":\s*"Paper"[^}]*\}', content)
    
    blockchain_papers = []
    
    for block in paper_blocks:
        name_match = re.search(r'"name":\s*"([^"]+)"', block)
        desc_match = re.search(r'"description":\s*"([^"]+)"', block)
        cat_match = re.search(r'"category":\s*\[([^\]]+)\]', block)
        
        if name_match:
            name = name_match.group(1).lower()
            desc = desc_match.group(1).lower() if desc_match else ""
            
            if 'blockchain' in name or 'blockchain' in desc:
                categories = []
                if cat_match:
                    cat_str = cat_match.group(1)
                    categories = [cat.strip().strip('\"') for cat in cat_str.split(',') if cat.strip()]
                
                blockchain_papers.append({
                    'name': name_match.group(1),
                    'description': desc_match.group(1) if desc_match else "",
                    'categories': categories
                })
    
    print(f"找到 {len(blockchain_papers)} 个blockchain相关论文:")
    
    for i, paper in enumerate(blockchain_papers):
        print(f"\n{i+1}. {paper['name']}")
        print(f"   当前标签: {paper['categories']}")
        if len(paper['description']) > 100:
            print(f"   描述: {paper['description'][:100]}...")
        else:
            print(f"   描述: {paper['description']}")
    
    return blockchain_papers

def analyze_sample_papers():
    """分析一些论文样本，查看标签与描述的匹配度"""
    print("\n=== 样本论文分析 ===")
    
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取前10个论文
    paper_blocks = re.findall(r'\{[^}]*"type":\s*"Paper"[^}]*\}', content)[:10]
    
    for i, block in enumerate(paper_blocks):
        name_match = re.search(r'"name":\s*"([^"]+)"', block)
        desc_match = re.search(r'"description":\s*"([^"]+)"', block)
        cat_match = re.search(r'"category":\s*\[([^\]]+)\]', block)
        
        if name_match and desc_match and cat_match:
            name = name_match.group(1)
            desc = desc_match.group(1)
            cat_str = cat_match.group(1)
            categories = [cat.strip().strip('\"') for cat in cat_str.split(',') if cat.strip()]
            
            print(f"\n{i+1}. {name}")
            print(f"   标签: {categories}")
            if len(desc) > 150:
                print(f"   描述: {desc[:150]}...")
            else:
                print(f"   描述: {desc}")
            
            # 分析描述中的关键词
            keywords = []
            desc_lower = desc.lower()
            if 'mutation' in desc_lower:
                keywords.append('mutation')
            if 'coverage' in desc_lower or 'guided' in desc_lower:
                keywords.append('coverage-guided')
            if 'symbolic' in desc_lower:
                keywords.append('symbolic-execution')
            if 'grammar' in desc_lower:
                keywords.append('grammar-based')
            if 'machine' in desc_lower or 'learning' in desc_lower or 'neural' in desc_lower:
                keywords.append('machine-learning')
            if 'blockchain' in desc_lower or 'smart' in desc_lower or 'contract' in desc_lower:
                keywords.append('blockchain')
            
            if keywords:
                print(f"   描述关键词: {keywords}")
                # 检查标签匹配度
                missing_tags = [kw for kw in keywords if kw not in categories]
                if missing_tags:
                    print(f"   ⚠️  缺少标签: {missing_tags}")

if __name__ == "__main__":
    analyze_current_tags()
    find_blockchain_papers()
    analyze_sample_papers()