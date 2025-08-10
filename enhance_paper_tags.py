#!/usr/bin/env python3
import json
import re
from typing import List, Dict, Set

def extract_keywords_from_title(title: str) -> Dict[str, List[str]]:
    """
    从论文标题提取关键词，为分类、领域和技术打标签
    """
    title_lower = title.lower()
    
    # 分类关键词映射
    category_mapping = {
        'mutation-based': ['mutation', 'mutational', 'mutator', 'afl', 'afl++'],
        'coverage-guided': ['coverage', 'guided', 'branch', 'path', 'edge'],
        'generation-based': ['generation', 'generative', 'grammar', 'model-based'],
        'symbolic-execution': ['symbolic', 'execution', 'smt', 'constraint'],
        'hybrid': ['hybrid', 'combined', 'mixed', 'multi-modal'],
        'directed': ['directed', 'target', 'goal', 'specific'],
        'differential': ['differential', 'comparison', 'comparative', 'diff'],
        'machine-learning': ['machine', 'learning', 'neural', 'ai', 'llm', 'deep'],
        'grammar-based': ['grammar', 'syntactic', 'parsing', 'syntax'],
        'black-box': ['black', 'box', 'without', 'source'],
        'white-box': ['white', 'box', 'source', 'code'],
        'gray-box': ['gray', 'grey', 'box', 'partial'],
        'concolic': ['concolic', 'concrete', 'symbolic'],
        'evolutionary': ['evolutionary', 'genetic', 'evolution'],
        'runtime': ['runtime', 'dynamic', 'execution'],
        'static': ['static', 'analysis', 'compile'],
        'adaptive': ['adaptive', 'smart', 'intelligent'],
        'automated': ['automated', 'automatic', 'auto'],
        'systematic': ['systematic', 'comprehensive', 'exhaustive']
    }
    
    # 领域关键词映射
    domain_mapping = {
        'binary-analysis': ['binary', 'executable', 'program', 'elf', 'pe'],
        'web': ['web', 'http', 'api', 'rest', 'graphql'],
        'kernel': ['kernel', 'os', 'operating', 'system', 'driver'],
        'network': ['network', 'protocol', 'packet', 'tcp', 'udp'],
        'iot': ['iot', 'embedded', 'device', 'firmware'],
        'android': ['android', 'apk', 'dalvik', 'art'],
        'javascript': ['javascript', 'js', 'node', 'browser', 'web'],
        'compiler': ['compiler', 'compilation', 'llvm', 'gcc'],
        'database': ['database', 'sql', 'query', 'dbms'],
        'crypto': ['crypto', 'cryptography', 'encryption', 'security'],
        'hardware': ['hardware', 'cpu', 'processor', 'fpga', 'verilog'],
        'virtualization': ['virtualization', 'vm', 'hypervisor', 'container'],
        'file-system': ['file', 'filesystem', 'storage', 'fs'],
        'memory': ['memory', 'heap', 'stack', 'allocation'],
        'security': ['security', 'vulnerability', 'exploit', 'attack'],
        'distributed': ['distributed', 'distributed', 'cluster'],
        'mobile': ['mobile', 'smartphone', 'app', 'application'],
        'cloud': ['cloud', 'aws', 'azure', 'gcp', 'service'],
        'blockchain': ['blockchain', 'smart', 'contract', 'bitcoin'],
        'ai/ml': ['ai', 'ml', 'model', 'neural', 'deep']
    }
    
    # 技术关键词映射
    technique_mapping = {
        'instrumentation': ['instrumentation', 'instrument', 'probe', 'hook'],
        'sanitizers': ['sanitizer', 'asan', 'ubsan', 'msan', 'tsan'],
        'taint-analysis': ['taint', 'flow', 'analysis', 'tracking'],
        'constraint-solving': ['constraint', 'solving', 'smt', 'z3'],
        'fuzzer-generation': ['fuzzer', 'generation', 'create', 'build'],
        'seed-selection': ['seed', 'selection', 'scheduling', 'prioritization'],
        'mutation-strategy': ['mutation', 'strategy', 'operator', 'transform'],
        'coverage-analysis': ['coverage', 'analysis', 'metrics', 'measurement'],
        'crash-analysis': ['crash', 'analysis', 'triage', 'reproduction'],
        'vulnerability-detection': ['vulnerability', 'detection', 'finding', 'bug'],
        'performance-optimization': ['performance', 'optimization', 'speed', 'efficient'],
        'scalability': ['scalability', 'scale', 'parallel', 'distributed'],
        'bug-reproduction': ['reproduction', 'reproduce', 'replay', 'minimal'],
        'code-analysis': ['code', 'analysis', 'static', 'dynamic'],
        'program-analysis': ['program', 'analysis', 'verification'],
        'software-testing': ['software', 'testing', 'quality', 'assurance'],
        'automated-testing': ['automated', 'testing', 'auto', 'self'],
        'security-testing': ['security', 'testing', 'penetration', 'assessment']
    }
    
    # 提取分类
    categories = []
    for category, keywords in category_mapping.items():
        if any(keyword in title_lower for keyword in keywords):
            categories.append(category)
    
    # 提取领域
    domains = []
    for domain, keywords in domain_mapping.items():
        if any(keyword in title_lower for keyword in keywords):
            domains.append(domain)
    
    # 提取技术
    techniques = []
    for technique, keywords in technique_mapping.items():
        if any(keyword in title_lower for keyword in keywords):
            techniques.append(technique)
    
    return {
        'categories': categories if categories else ['coverage-guided'],
        'domains': domains if domains else ['binary-analysis'],
        'techniques': techniques if techniques else ['mutation-strategy']
    }

def infer_language_from_context(title: str, description: str) -> List[str]:
    """
    从标题和描述推断实现语言
    """
    text = f"{title} {description}".lower()
    
    language_patterns = {
        'C': ['c', 'c language', 'c programming'],
        'C++': ['c++', 'cpp', 'cplusplus'],
        'Python': ['python', 'py'],
        'Java': ['java', 'jvm'],
        'JavaScript': ['javascript', 'js', 'node', 'browser'],
        'Rust': ['rust', 'rs'],
        'Go': ['go', 'golang'],
        'Swift': ['swift', 'ios'],
        'Kotlin': ['kotlin', 'android'],
        'Ruby': ['ruby', 'rails'],
        'PHP': ['php', 'web'],
        'TypeScript': ['typescript', 'ts'],
        'Assembly': ['assembly', 'asm', 'x86', 'arm'],
        'Verilog': ['verilog', 'hdl', 'hardware'],
        'WebAssembly': ['wasm', 'webassembly', 'wast']
    }
    
    languages = []
    for lang, patterns in language_patterns.items():
        if any(pattern in text for pattern in patterns):
            languages.append(lang)
    
    # 默认语言
    if not languages:
        if any(keyword in text for keyword in ['web', 'browser', 'javascript']):
            languages = ['JavaScript']
        elif any(keyword in text for keyword in ['kernel', 'system', 'driver']):
            languages = ['C']
        elif any(keyword in text for keyword in ['ml', 'ai', 'neural']):
            languages = ['Python']
        else:
            languages = ['C', 'C++']
    
    return languages

def enhance_paper_tags(paper: Dict) -> Dict:
    """
    为单篇论文增强标签
    """
    title = paper['name']
    description = paper['description']
    
    # 从标题提取关键词
    keywords = extract_keywords_from_title(title)
    
    # 从描述中提取额外信息
    desc_lower = description.lower()
    
    # 合并和去重
    categories = list(set(keywords['categories']))
    domains = list(set(keywords['domains']))
    techniques = list(set(keywords['techniques']))
    
    # 根据会议类型调整标签
    source = paper['source']
    year = paper['year']
    
    # 如果是顶级会议，可以添加一些高质量标签
    high_quality_conferences = ['USENIX Security', 'IEEE S&P', 'CCS', 'NDSS', 'ICSE', 'ASE', 'PLDI', 'SOSP']
    if any(conf in source for conf in high_quality_conferences):
        if 'machine-learning' not in categories:
            categories.append('machine-learning')
    
    # 根据年份添加时代标签
    if year >= 2020:
        if 'modern' not in techniques:
            techniques.append('modern')
    elif year <= 2015:
        if 'classic' not in techniques:
            techniques.append('classic')
    
    # 推断语言
    languages = infer_language_from_context(title, description)
    
    # 确保至少有一些基本标签
    if not categories:
        categories = ['coverage-guided']
    if not domains:
        domains = ['binary-analysis']
    if not techniques:
        techniques = ['mutation-strategy']
    
    return {
        **paper,
        'category': categories,
        'domain': domains,
        'technique': techniques,
        'language': languages
    }

def process_papers_data(input_file: str, output_file: str):
    """
    处理论文数据，重新打标签
    """
    print("开始处理论文数据，重新打标签...")
    
    # 读取现有数据
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取数据部分
    start = content.find('[')
    end = content.rfind(']')
    
    if start == -1 or end == -1:
        print("无法找到数据数组")
        return
    
    # 解析数据
    json_str = content[start:end+1]
    json_str = json_str.replace('false', 'False').replace('true', 'True')
    
    try:
        papers = eval(json_str)
    except Exception as e:
        print(f"解析错误: {e}")
        return
    
    print(f"原始数据包含 {len(papers)} 篇论文")
    
    # 重新打标签
    enhanced_papers = []
    tag_stats = {
        'categories': {},
        'domains': {},
        'techniques': {},
        'languages': {}
    }
    
    for i, paper in enumerate(papers):
        if paper['type'] == 'Paper':
            enhanced_paper = enhance_paper_tags(paper)
            enhanced_papers.append(enhanced_paper)
            
            # 统计标签使用情况
            for cat in enhanced_paper['category']:
                tag_stats['categories'][cat] = tag_stats['categories'].get(cat, 0) + 1
            for dom in enhanced_paper['domain']:
                tag_stats['domains'][dom] = tag_stats['domains'].get(dom, 0) + 1
            for tech in enhanced_paper['technique']:
                tag_stats['techniques'][tech] = tag_stats['techniques'].get(tech, 0) + 1
            for lang in enhanced_paper['language']:
                tag_stats['languages'][lang] = tag_stats['languages'].get(lang, 0) + 1
            
            if (i + 1) % 100 == 0:
                print(f"已处理 {i + 1} 篇论文...")
        else:
            enhanced_papers.append(paper)  # 保持工具不变
    
    print(f"处理完成！共处理 {len(enhanced_papers)} 个项目")
    
    # 生成TypeScript代码
    ts_code = """import { FuzzingItem } from "@/types";

export const fuzzingData: FuzzingItem[] = [
"""
    
    for paper in enhanced_papers:
        # 转义字符串中的特殊字符
        name = paper['name'].replace('"', '\\"')
        description = paper['description'].replace('"', '\\"')
        
        ts_code += f"""  {{
    id: "{paper['id']}",
    name: "{name}",
    type: "{paper['type']}",
    source: "{paper['source']}",
    year: {paper['year']},
    link: "{paper['link']}",
    category: {json.dumps(paper['category'], ensure_ascii=False)},
    domain: {json.dumps(paper['domain'], ensure_ascii=False)},
    technique: {json.dumps(paper['technique'], ensure_ascii=False)},
    language: {json.dumps(paper['language'], ensure_ascii=False)},
    openSource: {str(paper['openSource']).lower()},
    description: "{description}"
  }},
"""
    
    ts_code += "];\n"
    
    # 写入文件
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(ts_code)
    
    print(f"增强数据已写入 {output_file}")
    
    # 打印统计信息
    print("\n=== 标签统计 ===")
    
    def print_top_stats(stats_dict, title, top_n=15):
        print(f"\n{title} (前{top_n}个):")
        sorted_items = sorted(stats_dict.items(), key=lambda x: x[1], reverse=True)[:top_n]
        for item, count in sorted_items:
            print(f"  {item}: {count}")
    
    print_top_stats(tag_stats['categories'], "分类标签")
    print_top_stats(tag_stats['domains'], "领域标签")
    print_top_stats(tag_stats['techniques'], "技术标签")
    print_top_stats(tag_stats['languages'], "语言标签")
    
    return enhanced_papers

if __name__ == '__main__':
    input_file = 'data/fuzzingData.ts'
    output_file = 'data/fuzzingData_enhanced.ts'
    
    enhanced_papers = process_papers_data(input_file, output_file)
    
    print(f"\n=== 处理完成 ===")
    print(f"原始文件: {input_file}")
    print(f"增强文件: {output_file}")
    print(f"处理项目数: {len(enhanced_papers)}")