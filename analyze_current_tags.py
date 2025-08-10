#!/usr/bin/env python3
import re
from collections import Counter

def analyze_current_tags():
    """
    分析当前数据文件中的标签分布
    """
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取所有论文的数据块
    paper_blocks = []
    lines = content.split('\n')
    current_block = []
    in_paper = False
    
    for line in lines:
        if '{' in line and not in_paper:
            in_paper = True
            current_block = [line]
        elif '}' in line and in_paper:
            current_block.append(line)
            paper_blocks.append('\n'.join(current_block))
            current_block = []
            in_paper = False
        elif in_paper:
            current_block.append(line)
    
    # 分析标签
    categories = []
    domains = []
    techniques = []
    languages = []
    
    category_counter = Counter()
    domain_counter = Counter()
    technique_counter = Counter()
    language_counter = Counter()
    
    for block in paper_blocks:
        # 只处理论文
        if '"type": "Paper"' in block:
            # 提取category
            cat_match = re.search(r'"category":\s*\[([^\]]*)\]', block)
            if cat_match:
                cat_str = cat_match.group(1)
                cats = re.findall(r'"([^"]+)"', cat_str)
                for cat in cats:
                    categories.append(cat)
                    category_counter[cat] += 1
            
            # 提取domain
            dom_match = re.search(r'"domain":\s*\[([^\]]*)\]', block)
            if dom_match:
                dom_str = dom_match.group(1)
                doms = re.findall(r'"([^"]+)"', dom_str)
                for dom in doms:
                    domains.append(dom)
                    domain_counter[dom] += 1
            
            # 提取technique
            tech_match = re.search(r'"technique":\s*\[([^\]]*)\]', block)
            if tech_match:
                tech_str = tech_match.group(1)
                techs = re.findall(r'"([^"]+)"', tech_str)
                for tech in techs:
                    techniques.append(tech)
                    technique_counter[tech] += 1
            
            # 提取language
            lang_match = re.search(r'"language":\s*\[([^\]]*)\]', block)
            if lang_match:
                lang_str = lang_match.group(1)
                langs = re.findall(r'"([^"]+)"', lang_str)
                for lang in langs:
                    languages.append(lang)
                    language_counter[lang] += 1
    
    # 打印分析结果
    print("=== 当前标签分布分析 ===")
    print(f"处理论文数量: {len(paper_blocks)}")
    
    print(f"\n=== 分类标签 (前20个) ===")
    for cat, count in category_counter.most_common(20):
        print(f"  {cat}: {count} 篇")
    
    print(f"\n=== 领域标签 (前15个) ===")
    for dom, count in domain_counter.most_common(15):
        print(f"  {dom}: {count} 篇")
    
    print(f"\n=== 技术标签 (前15个) ===")
    for tech, count in technique_counter.most_common(15):
        print(f"  {tech}: {count} 篇")
    
    print(f"\n=== 语言标签 (前10个) ===")
    for lang, count in language_counter.most_common(10):
        print(f"  {lang}: {count} 篇")
    
    # 检查可能的格式问题
    print(f"\n=== 潜在问题检查 ===")
    
    # 检查是否有重复标签
    cat_counts = Counter(categories)
    duplicate_cats = [cat for cat, count in cat_counts.items() if count > 10]
    if duplicate_cats:
        print(f"高频分类标签: {duplicate_cats[:10]}")
    
    # 检查是否有格式不一致的标签
    all_categories = set(categories)
    inconsistent_formats = []
    
    for cat in all_categories:
        if ' ' in cat or '-' not in cat:
            inconsistent_formats.append(cat)
    
    if inconsistent_formats:
        print(f"格式可能不一致的标签: {inconsistent_formats[:10]}")
    
    # 找出一些具体的论文例子来验证
    print(f"\n=== 验证样例 ===")
    
    # 找一个包含特定标签的论文
    sample_papers = []
    for i, block in enumerate(paper_blocks[:5]):
        name_match = re.search(r'"name":\s*"([^"]+)"', block)
        cat_match = re.search(r'"category":\s*\[([^\]]*)\]', block)
        dom_match = re.search(r'"domain":\s*\[([^\]]*)\]', block)
        tech_match = re.search(r'"technique":\s*\[([^\]]*)\]', block)
        
        if name_match and cat_match:
            name = name_match.group(1)
            cats = re.findall(r'"([^"]+)"', cat_match.group(1))
            domains = re.findall(r'"([^"]+)"', dom_match.group(1)) if dom_match else []
            techs = re.findall(r'"([^"]+)"', tech_match.group(1)) if tech_match else []
            
            sample_papers.append({
                'name': name,
                'categories': cats,
                'domains': domains,
                'techniques': techs
            })
    
    for i, paper in enumerate(sample_papers[:3]):
        print(f"\n论文 {i+1}:")
        print(f"  标题: {paper['name']}")
        print(f"  分类: {paper['categories']}")
        print(f"  领域: {paper['domains']}")
        print(f"  技术: {paper['techniques']}")
    
    return {
        'categories': dict(category_counter),
        'domains': dict(domain_counter),
        'techniques': dict(technique_counter),
        'languages': dict(language_counter)
    }

if __name__ == '__main__':
    stats = analyze_current_tags()