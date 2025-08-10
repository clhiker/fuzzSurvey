#!/usr/bin/env python3
"""
简单快速的标签修复脚本
"""

import re
import json
from collections import defaultdict

def simple_fix():
    """直接解析数据文件并修复标签"""
    print("开始标签修复...")
    
    # 读取文件
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 找到fuzzingData数组
    start_idx = content.find('export const fuzzingData: FuzzingItem[] = [')
    if start_idx == -1:
        print("未找到数据数组")
        return
    
    start_idx = content.find('[', start_idx)
    end_idx = content.rfind(']')
    
    if start_idx == -1 or end_idx == -1:
        print("未找到数组边界")
        return
    
    # 提取数组内容
    array_content = content[start_idx:end_idx + 1]
    
    # 转换为Python列表
    try:
        # 修复JavaScript语法为Python语法
        py_content = array_content.replace('true', 'True').replace('false', 'False').replace('null', 'None')
        data = eval(py_content)
        print(f"成功解析 {len(data)} 条数据")
    except Exception as e:
        print(f"解析失败: {e}")
        return
    
    # 只处理论文
    papers = [item for item in data if item.get('type') == 'Paper']
    print(f"找到 {len(papers)} 篇论文")
    
    # 修复标签
    fixed_papers = []
    
    for i, paper in enumerate(papers):
        if i % 100 == 0:
            print(f"处理进度: {i}/{len(papers)}")
        
        fixed_paper = paper.copy()
        
        # 获取描述文本
        name = paper.get('name', '').lower()
        description = paper.get('description', '').lower()
        text = name + ' ' + description
        
        # 新标签
        new_categories = []
        new_domains = []
        new_techniques = []
        
        # Category 规则
        if any(word in text for word in ['symbolic', 'concolic', 'constraint', 'smt']):
            new_categories.append('symbolic-execution')
        elif any(word in text for word in ['grammar', 'syntax', 'parsing', 'parser']):
            new_categories.append('grammar-based')
        elif any(word in text for word in ['machine', 'learning', 'neural', 'ai', 'llm', 'transformer']):
            new_categories.append('machine-learning')
        elif any(word in text for word in ['coverage', 'guided', 'feedback']):
            new_categories.append('coverage-guided')
        elif any(word in text for word in ['directed', 'targeted', 'goal']):
            new_categories.append('directed')
        elif any(word in text for word in ['black', 'box', 'binary', 'closed']):
            new_categories.append('black-box')
        elif any(word in text for word in ['white', 'box', 'source']):
            new_categories.append('white-box')
        elif any(word in text for word in ['gray', 'grey', 'hybrid', 'partial']):
            new_categories.append('gray-box')
        else:
            # 默认只保留一些合理的标签
            if 'mutation' in text or 'fuzz' in text:
                new_categories.append('mutation-based')
        
        # Domain 规则
        if any(word in text for word in ['blockchain', 'smart', 'contract', 'ethereum', 'solidity', 'bitcoin']):
            new_domains.append('blockchain')
        elif any(word in text for word in ['web', 'http', 'api', 'browser', 'javascript']):
            new_domains.append('web')
        elif any(word in text for word in ['kernel', 'driver', 'operating', 'system', 'os']):
            new_domains.append('kernel')
        elif any(word in text for word in ['android', 'mobile', 'apk']):
            new_domains.append('android')
        elif any(word in text for word in ['network', 'protocol', 'packet', 'tcp', 'udp']):
            new_domains.append('network')
        elif any(word in text for word in ['iot', 'embedded', 'firmware', 'device']):
            new_domains.append('iot')
        elif any(word in text for word in ['compiler', 'llvm', 'gcc', 'compilation']):
            new_domains.append('compiler')
        elif any(word in text for word in ['database', 'sql', 'dbms']):
            new_domains.append('database')
        elif any(word in text for word in ['hardware', 'circuit', 'fpga', 'asic']):
            new_domains.append('hardware')
        elif any(word in text for word in ['crypto', 'encryption', 'cipher']):
            new_domains.append('crypto')
        elif any(word in text for word in ['binary', 'executable', 'native']):
            new_domains.append('binary-analysis')
        
        # Technique 规则
        if any(word in text for word in ['llm', 'language', 'model', 'gpt', 'transformer']):
            new_techniques.append('llm-based')
        elif any(word in text for word in ['machine', 'learning', 'neural', 'ai']):
            new_techniques.append('machine-learning')
        elif any(word in text for word in ['symbolic', 'concolic', 'constraint']):
            new_techniques.append('symbolic-execution')
        elif any(word in text for word in ['grammar', 'syntax', 'parsing']):
            new_techniques.append('grammar-based')
        elif any(word in text for word in ['differential', 'comparison', 'oracle']):
            new_techniques.append('differential')
        elif any(word in text for word in ['hybrid', 'combined', 'multi']):
            new_techniques.append('hybrid')
        elif any(word in text for word in ['concolic', 'mixed']):
            new_techniques.append('concolic')
        elif any(word in text for word in ['instrumentation', 'compile', 'runtime']):
            new_techniques.append('instrumentation')
        elif any(word in text for word in ['sanitizer', 'address', 'memory']):
            new_techniques.append('sanitizers')
        elif any(word in text for word in ['mutation', 'bitflip', 'arithmetic']):
            new_techniques.append('mutation-based')
        
        # 限制标签数量
        fixed_paper['category'] = new_categories[:3] if new_categories else ['mutation-based']
        fixed_paper['domain'] = new_domains[:2] if new_domains else ['binary-analysis']
        fixed_paper['technique'] = new_techniques[:3] if new_techniques else ['mutation-based']
        
        fixed_papers.append(fixed_paper)
        
        # 显示一些例子
        if i < 3:
            print(f"\n示例 {i+1}:")
            print(f"  名称: {paper['name']}")
            print(f"  原始category: {paper.get('category', [])}")
            print(f"  新category: {fixed_paper['category']}")
            print(f"  描述: {description[:100]}...")
    
    # 统计结果
    print("\n=== 修复后统计 ===")
    
    category_counter = defaultdict(int)
    domain_counter = defaultdict(int)
    technique_counter = defaultdict(int)
    blockchain_count = 0
    
    for paper in fixed_papers:
        for cat in paper['category']:
            category_counter[cat] += 1
        for dom in paper['domain']:
            domain_counter[dom] += 1
            if dom == 'blockchain':
                blockchain_count += 1
        for tech in paper['technique']:
            technique_counter[tech] += 1
    
    print(f"\nCategory 分布:")
    for cat, count in sorted(category_counter.items(), key=lambda x: x[1], reverse=True):
        pct = count / len(fixed_papers) * 100
        print(f"  {cat}: {count} ({pct:.1f}%)")
    
    print(f"\nDomain 分布:")
    for dom, count in sorted(domain_counter.items(), key=lambda x: x[1], reverse=True):
        pct = count / len(fixed_papers) * 100
        print(f"  {dom}: {count} ({pct:.1f}%)")
    
    print(f"\nTechnique 分布:")
    for tech, count in sorted(technique_counter.items(), key=lambda x: x[1], reverse=True):
        pct = count / len(fixed_papers) * 100
        print(f"  {tech}: {count} ({pct:.1f}%)")
    
    print(f"\nBlockchain相关论文: {blockchain_count}")
    
    # 找到blockchain论文
    blockchain_papers = [p for p in fixed_papers if 'blockchain' in p['domain']]
    print(f"Blockchain论文示例:")
    for paper in blockchain_papers[:3]:
        print(f"  - {paper['name']}")
    
    # 生成新文件
    generate_fixed_file(data, fixed_papers, 'data/fuzzingData_fixed.ts')
    
    print(f"\n✅ 修复完成!")
    print(f"新文件: data/fuzzingData_fixed.ts")
    print(f"建议备份原文件后替换")

def generate_fixed_file(original_data, fixed_papers, output_file):
    """生成修复后的文件"""
    
    # 合并数据 (保持工具不变)
    new_data = []
    for item in original_data:
        if item.get('type') == 'Paper':
            # 找到对应的修复版本
            fixed_paper = next((p for p in fixed_papers if p['id'] == item['id']), None)
            if fixed_paper:
                new_data.append(fixed_paper)
            else:
                new_data.append(item)
        else:
            new_data.append(item)
    
    # 生成TypeScript文件
    ts_content = '''import { FuzzingItem } from "@/types";

export const fuzzingData: FuzzingItem[] = [
'''
    
    for i, item in enumerate(new_data):
        if i > 0:
            ts_content += ',\n'
        
        ts_content += '  {\n'
        ts_content += f'    "id": "{item["id"]}",\n'
        ts_content += f'    "name": "{item["name"]}",\n'
        ts_content += f'    "type": "{item["type"]}",\n'
        ts_content += f'    "source": "{item["source"]}",\n'
        ts_content += f'    "year": {item["year"]},\n'
        ts_content += f'    "link": "{item["link"]}",\n'
        ts_content += f'    "category": {format_array(item["category"])},\n'
        ts_content += f'    "domain": {format_array(item["domain"])},\n'
        ts_content += f'    "technique": {format_array(item["technique"])},\n'
        ts_content += f'    "language": {format_array(item["language"])},\n'
        ts_content += f'    "openSource": {str(item["openSource"]).lower()},\n'
        
        if 'doi' in item:
            ts_content += f'    "doi": "{item["doi"]}",\n'
        
        ts_content += f'    "description": "{item["description"]}"\n'
        ts_content += '  }'
    
    ts_content += '\n];\n'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(ts_content)

def format_array(arr):
    """格式化数组"""
    if not arr:
        return "[]"
    return "[" + ", ".join(f'"{item}"' for item in arr) + "]"

if __name__ == "__main__":
    simple_fix()