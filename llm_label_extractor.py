#!/usr/bin/env python3
"""
使用本地大模型为所有论文提炼智能标签
"""

import json
import re
from ollama import chat
from ollama import ChatResponse
from typing import List, Dict, Set
from collections import defaultdict
import time

def extract_papers_from_data():
    """从数据文件中提取论文信息"""
    print("从数据文件中提取论文信息...")
    
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 使用正则表达式提取论文块
    # 匹配 { id: "...", name: "...", type: "Paper", ... } 结构
    paper_pattern = r'\{[^}]*"type":\s*"Paper"[^}]*"description":\s*"[^"]*"[^}]*\}'
    papers = []
    
    matches = re.findall(paper_pattern, content, re.DOTALL)
    
    for match in matches:
        # 提取各个字段
        id_match = re.search(r'"id":\s*"([^"]+)"', match)
        name_match = re.search(r'"name":\s*"([^"]+)"', match)
        desc_match = re.search(r'"description":\s*"([^"]+)"', match)
        year_match = re.search(r'"year":\s*(\d+)', match)
        source_match = re.search(r'"source":\s*"([^"]+)"', match)
        
        if id_match and name_match and desc_match:
            paper = {
                'id': id_match.group(1),
                'name': name_match.group(1),
                'description': desc_match.group(1),
                'year': int(year_match.group(1)) if year_match else 0,
                'source': source_match.group(1) if source_match else "Unknown"
            }
            papers.append(paper)
    
    print(f"提取了 {len(papers)} 篇论文")
    return papers

def create_label_extraction_prompt(abstract: str) -> str:
    """创建标签提取的提示词"""
    return f'''
You are an expert in software testing, fuzzing, and computer security with deep knowledge of academic research classification.

Please read the following abstract from a fuzz testing/security testing paper and extract descriptive labels that capture the UNIQUE characteristics and contributions of this specific work.

Abstract:
{abstract}

Instructions:
1. Extract ONLY the most distinctive and relevant labels (3-8 labels maximum)
2. Focus on what makes THIS PAPER SPECIAL and different from generic fuzzing papers
3. Avoid generic, overused terms like: "fuzzing", "testing", "security", "analysis", "evaluation", "study", "approach", "framework", "system"
4. Prioritize specific techniques, domains, innovations, and technical contributions
5. Use comma-separated format without numbers or bullet points
6. Each label should be 1-3 words, concise and technically meaningful

Examples of good specific labels:
- "smart contract", "blockchain", "BACnet protocol", "HVAC systems"
- "neural network guidance", "symbolic execution", "grammar generation"
- "embedded firmware", "kernel drivers", "web APIs"
- "coverage optimization", "seed scheduling", "path exploration"

Examples of bad generic labels to avoid:
- "fuzzing", "testing", "security", "analysis", "framework"

Please provide only the comma-separated labels:
'''

def extract_labels_with_llm(abstract: str, max_retries: int = 3) -> List[str]:
    """使用大模型提取标签"""
    
    prompt = create_label_extraction_prompt(abstract)
    
    for attempt in range(max_retries):
        try:
            response: ChatResponse = chat(
                model='gemma3n:e2b', 
                messages=[
                    {
                        "role": "system", 
                        "content": "You are an expert in software testing and security research classification. You provide concise, specific technical labels that capture the unique contributions of academic papers."
                    },
                    {
                        'role': 'user',
                        'content': prompt
                    },
                ]
            )
            
            labels_text = response.message.content.strip()
            
            # 清理和分割标签
            labels = []
            for label in labels_text.split(','):
                label = label.strip().lower()
                # 过滤掉通用标签
                if (label and 
                    label not in ['fuzzing', 'testing', 'security', 'analysis', 'evaluation', 
                                'study', 'approach', 'framework', 'system', 'method', 
                                'technique', 'tool', 'paper', 'research', 'based']):
                    labels.append(label)
            
            # 去重并限制数量
            unique_labels = list(dict.fromkeys(labels))  # 保持顺序去重
            return unique_labels[:8]  # 最多8个标签
            
        except Exception as e:
            print(f"LLM调用失败 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(2)  # 等待2秒后重试
            else:
                print(f"跳过该论文，使用默认标签")
                return []
    
    return []

def categorize_labels(labels: List[str]) -> Dict[str, List[str]]:
    """将标签分类到category, domain, technique"""
    
    # 定义分类规则
    category_keywords = {
        "symbolic-execution": ["symbolic", "concolic", "constraint", "smt"],
        "grammar-based": ["grammar", "syntax", "parsing", "parser", "language"],
        "machine-learning": ["machine", "learning", "neural", "ai", "llm", "transformer", "deep", "model"],
        "coverage-guided": ["coverage", "guided", "feedback", "path", "edge"],
        "mutation-based": ["mutation", "bitflip", "arithmetic"],
        "black-box": ["black", "box", "binary", "closed"],
        "white-box": ["white", "source", "instrumentation"],
        "gray-box": ["gray", "grey", "hybrid"],
        "directed": ["directed", "targeted", "goal"],
        "differential": ["differential", "comparison", "oracle"],
        "hybrid": ["hybrid", "combined", "multi"]
    }
    
    domain_keywords = {
        "blockchain": ["blockchain", "smart", "contract", "ethereum", "solidity", "bitcoin", "defi", "cryptocurrency"],
        "web": ["web", "http", "api", "rest", "browser", "javascript", "html", "css"],
        "kernel": ["kernel", "driver", "operating", "system", "os", "system call"],
        "network": ["network", "protocol", "packet", "tcp", "udp", "socket", "communication"],
        "iot": ["iot", "embedded", "firmware", "device", "sensor", "microcontroller"],
        "android": ["android", "mobile", "apk", "app"],
        "compiler": ["compiler", "compilation", "llvm", "gcc", "optimization", "static"],
        "database": ["database", "sql", "query", "dbms", "transaction"],
        "hardware": ["hardware", "circuit", "hdl", "verilog", "vhdl", "fpga", "asic"],
        "crypto": ["cryptographic", "encryption", "cryptography", "crypto", "cipher", "cryptanalysis"],
        "binary-analysis": ["binary", "executable", "elf", "pe", "native", "disassembly"]
    }
    
    technique_keywords = {
        "llm-based": ["llm", "large language", "gpt", "transformer", "language model"],
        "neural-guided": ["neural", "network", "deep", "brain"],
        "grammar-generation": ["grammar", "generation", "synthesis"],
        "symbolic-execution": ["symbolic", "concolic", "constraint", "solving"],
        "coverage-optimization": ["coverage", "optimization", "maximization"],
        "seed-scheduling": ["seed", "scheduling", "selection", "prioritization"],
        "path-exploration": ["path", "exploration", "state", "space"],
        "protocol-analysis": ["protocol", "analysis", "reverse", "specification"],
        "instrumentation": ["instrumentation", "compile", "runtime", "probe", "hook"],
        "sanitizers": ["sanitizer", "address", "memory", "undefined"],
        "constraint-solving": ["constraint", "solving", "smt", "z3"],
        "mutation-strategy": ["mutation", "strategy", "operator", "genetic"]
    }
    
    def classify_label(label: str, keywords: Dict[str, List[str]]) -> str:
        label_lower = label.lower()
        for category, words in keywords.items():
            if any(word in label_lower for word in words):
                return category
        return None
    
    categories = set()
    domains = set()
    techniques = set()
    
    for label in labels:
        # 尝试分类到各个维度
        cat = classify_label(label, category_keywords)
        if cat:
            categories.add(cat)
            continue
            
        dom = classify_label(label, domain_keywords)
        if dom:
            domains.add(dom)
            continue
            
        tech = classify_label(label, technique_keywords)
        if tech:
            techniques.add(tech)
            continue
        
        # 如果没有匹配到预定义分类，根据上下文判断
        label_lower = label.lower()
        if any(word in label_lower for word in ["network", "protocol", "packet"]):
            domains.add("network")
        elif any(word in label_lower for word in ["web", "api", "http"]):
            domains.add("web")
        elif any(word in label_lower for word in ["kernel", "driver", "os"]):
            domains.add("kernel")
        elif any(word in label_lower for word in ["blockchain", "contract", "ethereum"]):
            domains.add("blockchain")
        elif any(word in label_lower for word in ["machine", "neural", "ai", "learning"]):
            categories.add("machine-learning")
            techniques.add("machine-learning")
        elif any(word in label_lower for word in ["symbolic", "concolic"]):
            categories.add("symbolic-execution")
            techniques.add("symbolic-execution")
        elif any(word in label_lower for word in ["grammar", "syntax", "parsing"]):
            categories.add("grammar-based")
            techniques.add("grammar-based")
        elif any(word in label_lower for word in ["coverage", "guided"]):
            categories.add("coverage-guided")
            techniques.add("coverage-guided")
    
    return {
        "categories": list(categories)[:3] or ["mutation-based"],
        "domains": list(domains)[:2] or ["binary-analysis"],
        "techniques": list(techniques)[:3] or ["mutation-based"]
    }

def process_all_papers():
    """处理所有论文"""
    print("开始使用大模型提炼标签...")
    
    # 提取论文
    papers = extract_papers_from_data()
    
    if not papers:
        print("未能提取到论文数据")
        return
    
    processed_papers = []
    
    for i, paper in enumerate(papers):
        print(f"\n处理论文 {i+1}/{len(papers)}: {paper['name']}")
        print(f"描述: {paper['description'][:100]}...")
        
        # 使用大模型提取标签
        raw_labels = extract_labels_with_llm(paper['description'])
        
        if raw_labels:
            print(f"LLM提取的原始标签: {raw_labels}")
            
            # 分类标签
            categorized = categorize_labels(raw_labels)
            print(f"分类结果: {categorized}")
            
            # 创建修复后的论文数据
            fixed_paper = {
                'id': paper['id'],
                'name': paper['name'],
                'type': 'Paper',
                'source': paper['source'],
                'year': paper['year'],
                'link': '',  # 保持原样
                'category': categorized['categories'],
                'domain': categorized['domains'],
                'technique': categorized['techniques'],
                'language': ['C', 'C++'],  # 默认
                'openSource': False,
                'description': paper['description'],
                'doi': ''
            }
            
            processed_papers.append(fixed_paper)
        else:
            print(f"LLM提取失败，使用默认标签")
            # 创建默认标签的论文
            fixed_paper = {
                'id': paper['id'],
                'name': paper['name'],
                'type': 'Paper',
                'source': paper['source'],
                'year': paper['year'],
                'link': '',
                'category': ['mutation-based'],
                'domain': ['binary-analysis'],
                'technique': ['mutation-based'],
                'language': ['C', 'C++'],
                'openSource': False,
                'description': paper['description'],
                'doi': ''
            }
            processed_papers.append(fixed_paper)
        
        # 避免过于频繁的调用
        if i < len(papers) - 1:
            time.sleep(1)
    
    # 生成统计信息
    show_statistics(processed_papers)
    
    # 生成新文件
    generate_llm_fixed_file(processed_papers)
    
    return processed_papers

def show_statistics(papers):
    """显示统计信息"""
    print(f"\n=== LLM标签提炼结果统计 ===")
    print(f"处理论文总数: {len(papers)}")
    
    # 统计标签分布
    category_counter = defaultdict(int)
    domain_counter = defaultdict(int)
    technique_counter = defaultdict(int)
    
    blockchain_count = 0
    
    for paper in papers:
        for cat in paper['category']:
            category_counter[cat] += 1
        for dom in paper['domain']:
            domain_counter[dom] += 1
            if dom == 'blockchain':
                blockchain_count += 1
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
    
    print(f"\nBlockchain相关论文: {blockchain_count}")
    
    # 显示区块链论文示例
    blockchain_papers = [p for p in papers if 'blockchain' in p['domain']]
    print(f"Blockchain论文示例:")
    for paper in blockchain_papers[:5]:
        print(f"  - {paper['name']}")
        print(f"    标签: {paper['category']} | {paper['domain']} | {paper['technique']}")

def generate_llm_fixed_file(papers, output_file='data/fuzzingData_llm_fixed.ts'):
    """生成LLM修复后的数据文件"""
    print(f"\n生成LLM修复后的数据文件: {output_file}")
    
    ts_content = '''import { FuzzingItem } from "@/types";

export const fuzzingData: FuzzingItem[] = [
'''
    
    for i, paper in enumerate(papers):
        if i > 0:
            ts_content += ',\n'
        
        ts_content += '  {\n'
        ts_content += f'    "id": "{paper["id"]}",\n'
        ts_content += f'    "name": "{paper["name"]}",\n'
        ts_content += f'    "type": "{paper["type"]}",\n'
        ts_content += f'    "source": "{paper["source"]}",\n'
        ts_content += f'    "year": {paper["year"]},\n'
        ts_content += f'    "link": "{paper["link"]}",\n'
        ts_content += f'    "category": {format_array(paper["category"])},\n'
        ts_content += f'    "domain": {format_array(paper["domain"])},\n'
        ts_content += f'    "technique": {format_array(paper["technique"])},\n'
        ts_content += f'    "language": {format_array(paper["language"])},\n'
        ts_content += f'    "openSource": {str(paper["openSource"]).lower()},\n'
        
        if paper.get('doi'):
            ts_content += f'    "doi": "{paper["doi"]}",\n'
        
        ts_content += f'    "description": "{paper["description"]}"\n'
        ts_content += '  }'
    
    ts_content += '\n];\n'
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(ts_content)
    
    print(f"✅ LLM修复数据文件已生成: {output_file}")

def format_array(arr):
    """格式化数组"""
    if not arr:
        return "[]"
    return "[" + ", ".join(f'"{item}"' for item in arr) + "]"

def test_llm_extraction():
    """测试LLM标签提取功能"""
    print("=== 测试LLM标签提取 ===")
    
    test_abstracts = [
        "This paper introduces BASE, a specialized fuzzer for Building Automation Systems (BAS) that automatically identifies protocol structures, dynamically instruments clients for code coverage analysis, and monitors responses for new coverage areas. We evaluated BASE on various BAS servers and clients, uncovering 13 new vulnerabilities in HVAC and lighting control systems.",
        
        "We present SmartFuzz, a machine learning-based approach that uses neural networks to guide fuzzing of web APIs. Our method leverages transformer models to predict interesting input mutations and has discovered 23 vulnerabilities in production web services including REST and GraphQL endpoints.",
        
        "This work describes BlockChainFuzzer, a targeted fuzzing framework for smart contracts written in Solidity. Our approach combines symbolic execution with concrete execution to explore state spaces more effectively and has found critical vulnerabilities in DeFi protocols on Ethereum."
    ]
    
    for i, abstract in enumerate(test_abstracts):
        print(f"\n测试案例 {i+1}:")
        print(f"摘要: {abstract[:100]}...")
        
        labels = extract_labels_with_llm(abstract)
        categorized = categorize_labels(labels)
        
        print(f"提取的标签: {labels}")
        print(f"分类结果: {categorized}")

if __name__ == "__main__":
    # 首先运行测试
    test_llm_extraction()
    
    # 询问是否继续处理所有论文
    response = input("\n是否继续处理所有论文？这将需要较长时间 (y/n): ")
    if response.lower() == 'y':
        process_all_papers()
    else:
        print("已取消处理")