#!/usr/bin/env python3
"""
简化的标签修复脚本：基于论文描述重新生成准确标签
"""

import re
from collections import defaultdict

def extract_papers_from_file():
    """从数据文件中提取论文信息"""
    print("从数据文件中提取论文信息...")
    
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    papers = []
    current_paper = {}
    in_paper = False
    
    for line in lines:
        line = line.strip()
        
        if line.startswith('{') and not in_paper:
            # 开始新对象
            current_paper = {}
            in_paper = True
        elif line.startswith('}') and in_paper:
            # 结束对象
            if 'type' in current_paper:
                # 调试信息
                if current_paper['type'] == '"Paper"':
                    papers.append(current_paper)
                else:
                    print(f"Skipping non-paper: {current_paper.get('type')}")
            else:
                print("Paper without type field")
            current_paper = {}
            in_paper = False
        elif in_paper and ':' in line:
            # 解析字段
            parts = line.split(':', 1)
            if len(parts) == 2:
                key = parts[0].strip()
                value = parts[1].strip()
                
                # 保存原始字符串值
                current_paper[key] = value
    
    print(f"提取了 {len(papers)} 篇论文")
    return papers

def extract_array(csv_string):
    """从CSV字符串中提取数组"""
    if not csv_string:
        return []
    
    items = []
    for item in csv_string.split(','):
        item = item.strip().strip('"')
        if item:
            items.append(item)
    
    return items

def generate_smart_tags(name, description, original_tags):
    """基于名称和描述生成智能标签"""
    text = f"{name} {description}".lower()
    
    # 定义关键词映射
    category_mapping = {
        "mutation-based": ["mutation", "mutational", "mutate", "afl", "libfuzzer"],
        "coverage-guided": ["coverage", "guided", "feedback", "edge coverage", "branch coverage"],
        "grammar-based": ["grammar", "syntax", "parsing", "parser"],
        "symbolic-execution": ["symbolic", "concolic", "constraint", "smt"],
        "black-box": ["black-box", "black box", "without source", "binary-only"],
        "white-box": ["white-box", "white box", "source code", "instrumentation"],
        "gray-box": ["gray-box", "gray box", "hybrid", "partial"],
        "machine-learning": ["machine learning", "ml", "neural network", "deep learning", "reinforcement", "ai", "llm", "transformer"],
        "directed": ["directed", "targeted", "goal-directed"],
        "hybrid": ["hybrid", "combined", "multi approach"]
    }
    
    domain_mapping = {
        "binary-analysis": ["binary", "executable", "elf", "pe", "native code"],
        "web": ["web", "http", "api", "rest", "javascript", "browser", "web application"],
        "blockchain": ["blockchain", "smart contract", "ethereum", "solidity", "cryptocurrency", "bitcoin", "defi"],
        "kernel": ["kernel", "driver", "operating system", "os", "system call", "device driver"],
        "network": ["network", "protocol", "packet", "tcp", "udp", "socket"],
        "iot": ["iot", "internet of things", "embedded", "firmware", "device"],
        "android": ["android", "mobile", "apk", "mobile app"],
        "compiler": ["compiler", "compilation", "llvm", "gcc", "clang", "static analysis"],
        "database": ["database", "sql", "query", "dbms"],
        "hardware": ["hardware", "circuit", "hdl", "verilog", "vhdl", "fpga", "asic"],
        "crypto": ["cryptographic", "encryption", "cryptography", "crypto", "cipher"]
    }
    
    technique_mapping = {
        "mutation-based": ["mutation", "bitflip", "arithmetic", "havoc", "genetic algorithm"],
        "machine-learning": ["machine learning", "neural network", "deep learning", "reinforcement", "model", "training"],
        "grammar-based": ["grammar", "syntax", "parsing", "language specification"],
        "symbolic-execution": ["symbolic execution", "concolic execution", "path exploration"],
        "differential": ["differential", "comparison", "differencing", "differential testing"],
        "hybrid": ["hybrid", "combined", "multi", "integrated"],
        "llm-based": ["llm", "large language model", "gpt", "transformer", "language model"],
        "instrumentation": ["instrumentation", "compile-time", "runtime", "probe"],
        "sanitizers": ["sanitizer", "address sanitizer", "memory sanitizer"],
        "concolic": ["concolic", "concrete and symbolic", "mixed execution"]
    }
    
    def extract_tags(text, mapping):
        tags = set()
        for tag, keywords in mapping.items():
            for keyword in keywords:
                if keyword in text:
                    tags.add(tag)
                    break
        return tags
    
    categories = extract_tags(text, category_mapping)
    domains = extract_tags(text, domain_mapping)
    techniques = extract_tags(text, technique_mapping)
    
    # 如果没有找到标签，保留部分原始标签（避免过度使用mutation-based）
    if not categories:
        categories = {cat for cat in original_tags if cat != "mutation-based"}
        if not categories:
            categories = {"mutation-based"}  # 作为最后手段
    
    # 优先级排序和去重
    category_priority = [
        "symbolic-execution", "grammar-based", "machine-learning", 
        "coverage-guided", "directed", "hybrid", "gray-box", 
        "white-box", "black-box", "mutation-based"
    ]
    
    domain_priority = [
        "blockchain", "web", "android", "kernel", "network", "iot",
        "compiler", "database", "hardware", "crypto", "binary-analysis"
    ]
    
    technique_priority = [
        "llm-based", "machine-learning", "symbolic-execution", "grammar-based",
        "differential", "hybrid", "concolic", "instrumentation", "sanitizers", "mutation-based"
    ]
    
    def sort_tags(tags, priority):
        sorted_tags = []
        for tag in priority:
            if tag in tags:
                sorted_tags.append(tag)
                tags.remove(tag)
        sorted_tags.extend(sorted(tags))
        return sorted_tags
    
    final_categories = sort_tags(categories, category_priority)[:3]
    final_domains = sort_tags(domains, domain_priority)[:2]
    final_techniques = sort_tags(techniques, technique_priority)[:3]
    
    return final_categories, final_domains, final_techniques

def process_papers(papers):
    """处理所有论文"""
    print("开始处理论文标签...")
    
    processed_papers = []
    
    for i, paper in enumerate(papers):
        if i % 100 == 0:
            print(f"处理进度: {i}/{len(papers)}")
        
        # 解析字段值
        name = clean_string(paper.get('"name"', ''))
        description = clean_string(paper.get('"description"', ''))
        source = clean_string(paper.get('"source"', ''))
        year = parse_year(paper.get('"year"', '0'))
        original_category = parse_array(paper.get('"category"', '[]'))
        
        categories, domains, techniques = generate_smart_tags(name, description, original_category)
        
        processed_paper = {
            'id': clean_string(paper.get('"id"', '')),
            'name': name,
            'type': "Paper",
            'year': year,
            'source': source,
            'link': clean_string(paper.get('"link"', '')),
            'category': categories,
            'domain': domains,
            'technique': techniques,
            'language': ["C", "C++"],  # 默认值，可以后续优化
            'openSource': paper.get('"openSource"', 'false') == 'true',
            'description': description,
            'doi': clean_string(paper.get('"doi"', ''))
        }
        
        processed_papers.append(processed_paper)
        
        # 显示一些例子
        if i < 5:
            print(f"\n--- 论文 {i+1} ---")
            print(f"名称: {name}")
            print(f"原始标签: {original_category}")
            print(f"新标签: {categories}")
            print(f"描述关键词: {description.lower()[:100]}...")
    
    return processed_papers

def clean_string(value):
    """清理字符串值"""
    if not value:
        return ""
    return value.strip('"')

def parse_year(value):
    """解析年份"""
    try:
        return int(clean_string(value))
    except:
        return 0

def parse_array(value):
    """解析数组值"""
    if not value:
        return []
    
    value = value.strip()
    if value.startswith('[') and value.endswith(']'):
        value = value[1:-1]
    
    items = []
    for item in value.split(','):
        item = item.strip().strip('"')
        if item:
            items.append(item)
    
    return items

def generate_output_file(papers, output_file):
    """生成输出文件"""
    print(f"生成输出文件: {output_file}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('import { FuzzingItem } from "@/types";\n\n')
        f.write('export const fuzzingData: FuzzingItem[] = [\n')
        
        for i, paper in enumerate(papers):
            if i > 0:
                f.write(',\n')
            
            f.write('  {\n')
            f.write(f'    "id": "{paper["id"]}",\n')
            f.write(f'    "name": "{paper["name"]}",\n')
            f.write(f'    "type": "{paper["type"]}",\n')
            f.write(f'    "source": "{paper["source"]}",\n')
            f.write(f'    "year": {paper["year"]},\n')
            f.write(f'    "link": "{paper["link"]}",\n')
            f.write(f'    "category": {format_array(paper["category"])},\n')
            f.write(f'    "domain": {format_array(paper["domain"])},\n')
            f.write(f'    "technique": {format_array(paper["technique"])},\n')
            f.write(f'    "language": {format_array(paper["language"])},\n')
            f.write(f'    "openSource": {str(paper["openSource"]).lower()},\n')
            f.write(f'    "description": "{paper["description"]}"\n')
            f.write('  }')
        
        f.write('\n];\n')

def format_array(arr):
    """格式化数组为TypeScript格式"""
    if not arr:
        return "[]"
    
    items = [f'"{item}"' for item in arr]
    return f"[{', '.join(items)}]"

def show_statistics(papers):
    """显示统计信息"""
    print("\n=== 处理结果统计 ===")
    print(f"总论文数: {len(papers)}")
    
    # 统计标签分布
    category_counter = defaultdict(int)
    domain_counter = defaultdict(int)
    technique_counter = defaultdict(int)
    
    for paper in papers:
        for cat in paper['category']:
            category_counter[cat] += 1
        for dom in paper['domain']:
            domain_counter[dom] += 1
        for tech in paper['technique']:
            technique_counter[tech] += 1
    
    print(f"\nCategory标签分布:")
    for cat, count in sorted(category_counter.items(), key=lambda x: x[1], reverse=True):
        percentage = count / len(papers) * 100
        print(f"  {cat}: {count} ({percentage:.1f}%)")
    
    print(f"\nDomain标签分布:")
    for dom, count in sorted(domain_counter.items(), key=lambda x: x[1], reverse=True):
        percentage = count / len(papers) * 100
        print(f"  {dom}: {count} ({percentage:.1f}%)")
    
    print(f"\nTechnique标签分布:")
    for tech, count in sorted(technique_counter.items(), key=lambda x: x[1], reverse=True):
        percentage = count / len(papers) * 100
        print(f"  {tech}: {count} ({percentage:.1f}%)")
    
    # 查找blockchain相关论文
    blockchain_papers = [p for p in papers if 'blockchain' in p['domain'] or 'smart contract' in p['name'].lower() or 'blockchain' in p['name'].lower()]
    print(f"\nBlockchain相关论文: {len(blockchain_papers)}")
    for paper in blockchain_papers[:5]:  # 显示前5个
        print(f"  - {paper['name']}")

def main():
    # 提取论文
    papers = extract_papers_from_file()
    
    if not papers:
        print("未提取到论文数据")
        return
    
    # 处理标签
    processed_papers = process_papers(papers)
    
    # 生成输出文件
    output_file = 'data/fuzzingData_smart_fixed.ts'
    generate_output_file(processed_papers, output_file)
    
    # 显示统计信息
    show_statistics(processed_papers)
    
    print(f"\n✅ 标签优化完成！")
    print(f"新生成的数据文件: {output_file}")
    print(f"请使用新文件替换原有的 fuzzingData.ts 以获得更好的筛选效果")

if __name__ == "__main__":
    main()