#!/usr/bin/env python3
import re

def test_filter_accuracy():
    """
    测试筛选准确性：选择特定标签，检查返回的论文是否真的包含该标签
    """
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取所有论文
    paper_blocks = []
    lines = content.split('\n')
    current_block = []
    
    for line in lines:
        if '{' in line and len(current_block) == 0:
            current_block = [line]
        elif '}' in line and len(current_block) > 0:
            current_block.append(line)
            paper_blocks.append('\n'.join(current_block))
            current_block = []
        elif len(current_block) > 0:
            current_block.append(line)
    
    # 分析论文和它们的标签
    papers_with_tags = []
    
    for i, block in enumerate(paper_blocks):
        if '"type": "Paper"' in block:
            name_match = re.search(r'"name":\s*"([^"]+)"', block)
            cat_match = re.search(r'"category":\s*\[([^\]]*)\]', block)
            dom_match = re.search(r'"domain":\s*\[([^\]]*)\]', block)
            tech_match = re.search(r'"technique":\s*\[([^\]]*)\]', block)
            
            if name_match:
                name = name_match.group(1)
                
                # 提取标签
                categories = re.findall(r'"([^"]+)"', cat_match.group(1)) if cat_match else []
                domains = re.findall(r'"([^"]+)"', dom_match.group(1)) if dom_match else []
                techniques = re.findall(r'"([^"]+)"', tech_match.group(1)) if tech_match else []
                
                papers_with_tags.append({
                    'index': i,
                    'name': name,
                    'categories': categories,
                    'domains': domains,
                    'techniques': techniques
                })
    
    print(f"共分析 {len(papers_with_tags)} 篇论文")
    
    # 测试常见标签的准确性
    test_tags = [
        'mutation-based',
        'coverage-guided', 
        'machine-learning',
        'kernel',
        'web',
        'compiler',
        'binary-analysis',
        'symbolic-execution'
    ]
    
    print(f"\n=== 标签筛选准确性测试 ===")
    
    for test_tag in test_tags:
        # 统计应该包含该标签的论文数
        expected_count = 0
        expected_papers = []
        
        for paper in papers_with_tags:
            if (test_tag in paper['categories'] or 
                test_tag in paper['domains'] or 
                test_tag in paper['techniques']):
                expected_count += 1
                expected_papers.append(paper['name'])
        
        print(f"\n标签: '{test_tag}'")
        print(f"  期望命中论文数: {expected_count}")
        
        if expected_count > 0:
            print(f"  示例论文: {expected_papers[:3]}")
        else:
            print(f"  警告: 该标签在论文中不存在!")
    
    # 检查标签不一致问题
    print(f"\n=== 潜在标签不一致问题 ===")
    
    # 检查是否有大小写不一致
    all_categories = set()
    all_domains = set()
    all_techniques = set()
    
    for paper in papers_with_tags:
        all_categories.update(paper['categories'])
        all_domains.update(paper['domains'])
        all_techniques.update(paper['techniques'])
    
    # 检查相似标签
    similar_tags = []
    for cat in all_categories:
        # 检查大小写变体
        variants = [cat.lower(), cat.upper(), cat.capitalize()]
        if len(set(variants)) > 1:
            similar_tags.append((cat, variants))
    
    if similar_tags:
        print("可能的大小写不一致标签:")
        for tag, variants in similar_tags[:10]:
            print(f"  {tag}: {variants}")
    
    # 检查连字符使用
    hyphen_issues = []
    for tag in all_categories | all_domains | all_techniques:
        if ' ' in tag and '-' not in tag:
            hyphen_issues.append(tag)
    
    if hyphen_issues:
        print(f"可能需要连字符的标签: {hyphen_issues[:10]}")
    
    # 输出标签统计
    print(f"\n=== 标签统计 ===")
    print(f"唯一分类标签数: {len(all_categories)}")
    print(f"唯一领域标签数: {len(all_domains)}")
    print(f"唯一技术标签数: {len(all_techniques)}")
    
    print(f"\n分类标签: {sorted(all_categories)[:20]}")
    print(f"领域标签: {sorted(all_domains)[:15]}")
    print(f"技术标签: {sorted(all_techniques)[:15]}")
    
    return {
        'total_papers': len(papers_with_tags),
        'categories': all_categories,
        'domains': all_domains,
        'techniques': all_techniques
    }

if __name__ == '__main__':
    result = test_filter_accuracy()