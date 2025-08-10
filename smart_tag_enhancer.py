#!/usr/bin/env python3
import json
import re

def get_enhanced_tags(title: str, description: str, source: str, year: int, item_type: str):
    """
    基于论文标题和描述生成增强的标签
    """
    text = f"{title} {description}".lower()
    
    # 初始化标签
    categories = []
    domains = []
    techniques = []
    languages = []
    
    # === 分类标签提取 ===
    category_keywords = {
        'mutation-based': ['mutation', 'afl', 'honggfuzz', 'mutator', 'mutational'],
        'coverage-guided': ['coverage', 'guided', 'branch', 'path', 'edge'],
        'generation-based': ['generation', 'grammar', 'model-based', 'syntactic'],
        'symbolic-execution': ['symbolic', 'execution', 'smt', 'constraint', 'klee'],
        'hybrid': ['hybrid', 'combined', 'mixed', 'multi-modal'],
        'directed': ['directed', 'target', 'goal', 'specific'],
        'differential': ['differential', 'comparison', 'diff', 'comparative'],
        'machine-learning': ['machine', 'learning', 'neural', 'ai', 'llm', 'deep', 'gpt'],
        'grammar-based': ['grammar', 'syntactic', 'parsing', 'syntax'],
        'black-box': ['black', 'box', 'without', 'source'],
        'white-box': ['white', 'box', 'source', 'code'],
        'gray-box': ['gray', 'grey', 'box', 'partial'],
        'concolic': ['concolic'],
        'evolutionary': ['evolutionary', 'genetic'],
        'runtime': ['runtime', 'dynamic'],
        'static': ['static', 'analysis'],
        'adaptive': ['adaptive', 'smart', 'intelligent'],
        'systematic': ['systematic', 'comprehensive']
    }
    
    for category, keywords in category_keywords.items():
        if any(keyword in text for keyword in keywords):
            categories.append(category)
    
    # === 领域标签提取 ===
    domain_keywords = {
        'binary-analysis': ['binary', 'executable', 'program', 'elf', 'pe'],
        'web': ['web', 'http', 'api', 'rest', 'graphql', 'javascript'],
        'kernel': ['kernel', 'os', 'operating', 'system', 'driver'],
        'network': ['network', 'protocol', 'packet', 'tcp', 'udp'],
        'iot': ['iot', 'embedded', 'device', 'firmware'],
        'android': ['android', 'apk', 'dalvik', 'art'],
        'javascript': ['javascript', 'js', 'node', 'browser'],
        'compiler': ['compiler', 'compilation', 'llvm', 'gcc'],
        'database': ['database', 'sql', 'query'],
        'crypto': ['crypto', 'cryptography', 'encryption'],
        'hardware': ['hardware', 'cpu', 'processor', 'fpga', 'verilog'],
        'virtualization': ['virtualization', 'vm', 'hypervisor'],
        'file-system': ['file', 'filesystem', 'storage'],
        'memory': ['memory', 'heap', 'stack'],
        'security': ['security', 'vulnerability', 'exploit'],
        'distributed': ['distributed', 'cluster'],
        'mobile': ['mobile', 'smartphone'],
        'cloud': ['cloud', 'aws', 'azure'],
        'blockchain': ['blockchain', 'smart', 'contract'],
        'ai/ml': ['ai', 'ml', 'model', 'neural']
    }
    
    for domain, keywords in domain_keywords.items():
        if any(keyword in text for keyword in keywords):
            domains.append(domain)
    
    # === 技术标签提取 ===
    technique_keywords = {
        'instrumentation': ['instrumentation', 'instrument', 'probe'],
        'sanitizers': ['sanitizer', 'asan', 'ubsan', 'msan', 'tsan'],
        'taint-analysis': ['taint', 'flow'],
        'constraint-solving': ['constraint', 'solving', 'smt', 'z3'],
        'seed-selection': ['seed', 'selection', 'scheduling'],
        'mutation-strategy': ['mutation', 'operator'],
        'coverage-analysis': ['coverage', 'analysis'],
        'crash-analysis': ['crash', 'triage'],
        'vulnerability-detection': ['vulnerability', 'bug'],
        'performance-optimization': ['performance', 'optimization'],
        'scalability': ['scalability', 'parallel'],
        'bug-reproduction': ['reproduction', 'reproduce'],
        'automated-testing': ['automated', 'automatic'],
        'security-testing': ['security', 'penetration'],
        'edge-coverage': ['edge'],
        'path-coverage': ['path'],
        'branch-coverage': ['branch'],
        'grammar-inference': ['grammar', 'inference'],
        'neural-network': ['neural', 'network'],
        'large-language-model': ['llm', 'large', 'language'],
        'gradient-descent': ['gradient', 'descent'],
        'genetic-algorithm': ['genetic', 'algorithm'],
        'feedback-driven': ['feedback', 'driven']
    }
    
    for technique, keywords in technique_keywords.items():
        if any(keyword in text for keyword in keywords):
            techniques.append(technique)
    
    # === 语言推断 ===
    language_patterns = {
        'C': ['c', 'c language', 'kernel', 'system'],
        'C++': ['c++', 'cpp', 'compiler', 'llvm'],
        'Python': ['python', 'ml', 'ai', 'neural'],
        'Java': ['java', 'android', 'jvm'],
        'JavaScript': ['javascript', 'js', 'node', 'browser', 'web'],
        'Rust': ['rust', 'memory', 'safe'],
        'Go': ['go', 'golang', 'concurrent'],
        'Swift': ['swift', 'ios'],
        'Kotlin': ['kotlin', 'android'],
        'TypeScript': ['typescript', 'ts'],
        'Assembly': ['assembly', 'x86', 'arm'],
        'Verilog': ['verilog', 'hardware', 'hdl'],
        'WebAssembly': ['wasm', 'webassembly']
    }
    
    for lang, patterns in language_patterns.items():
        if any(pattern in text for pattern in patterns):
            languages.append(lang)
    
    # === 智能默认值 ===
    
    # 如果没有分类标签，根据默认规则添加
    if not categories:
        if item_type == 'Tool':
            categories = ['mutation-based', 'coverage-guided']
        else:
            categories = ['coverage-guided']
    
    # 如果没有领域标签，添加默认值
    if not domains:
        if any(word in text for word in ['web', 'http', 'api']):
            domains = ['web']
        elif any(word in text for word in ['kernel', 'driver', 'os']):
            domains = ['kernel']
        elif any(word in text for word in ['compiler', 'compilation']):
            domains = ['compiler']
        elif any(word in text for word in ['ai', 'ml', 'neural']):
            domains = ['ai/ml']
        else:
            domains = ['binary-analysis']
    
    # 如果没有技术标签，根据默认规则添加
    if not techniques:
        if 'machine-learning' in categories:
            techniques = ['neural-network']
        elif 'symbolic-execution' in categories:
            techniques = ['constraint-solving']
        elif item_type == 'Tool':
            techniques = ['instrumentation']
        else:
            techniques = ['mutation-strategy']
    
    # 如果没有语言，根据上下文推断
    if not languages:
        if any(word in text for word in ['web', 'browser', 'javascript']):
            languages = ['JavaScript']
        elif any(word in text for word in ['kernel', 'system', 'driver']):
            languages = ['C']
        elif any(word in text for word in ['ml', 'ai', 'neural', 'python']):
            languages = ['Python']
        elif any(word in text for word in ['compiler', 'llvm']):
            languages = ['C++']
        else:
            languages = ['C', 'C++']
    
    # === 特殊增强 ===
    
    # 高质量会议增强
    high_quality_conferences = ['USENIX Security', 'IEEE S&P', 'CCS', 'NDSS', 'ICSE', 'ASE', 'PLDI', 'SOSP', 'OSDI']
    if any(conf in source for conf in high_quality_conferences):
        if 'machine-learning' not in categories and any(word in text for word in ['ai', 'ml', 'neural', 'learning']):
            categories.append('machine-learning')
        if 'performance-optimization' not in techniques and year >= 2018:
            techniques.append('performance-optimization')
    
    # 年代增强
    if year >= 2022:
        if 'large-language-model' not in techniques and any(word in text for word in ['llm', 'gpt', 'prompt']):
            techniques.append('large-language-model')
    elif year <= 2016:
        if 'classic' not in techniques:
            techniques.append('classic')
    
    # 去重并返回
    return {
        'categories': list(set(categories)),
        'domains': list(set(domains)),
        'techniques': list(set(techniques)),
        'languages': list(set(languages))
    }

def process_data_file(input_path: str, output_path: str):
    """
    处理数据文件，为每篇论文重新打标签
    """
    print("开始重新打标签...")
    
    # 读取文件
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取数据部分
    start = content.find('[')
    end = content.rfind(']')
    
    if start == -1 or end == -1:
        print("无法找到数据数组")
        return False
    
    # 手动解析，避免eval的复杂性问题
    data_str = content[start:end+1]
    lines = data_str.split('\n')
    
    # 简化的解析：找到所有id字段来确定数据项
    items = []
    current_item = []
    brace_count = 0
    
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('{'):
            if brace_count == 0:
                current_item = []
            brace_count += 1
            current_item.append(stripped)
        elif stripped.startswith('}') and brace_count > 0:
            current_item.append(stripped)
            brace_count -= 1
            if brace_count == 0:
                items.append('\n'.join(current_item))
        elif brace_count > 0:
            current_item.append(stripped)
    
    print(f"解析出 {len(items)} 个数据项")
    
    # 处理每个数据项
    enhanced_items = []
    stats = {
        'categories': {},
        'domains': {},
        'techniques': {},
        'languages': {}
    }
    
    for i, item_str in enumerate(items):
        # 提取基本信息
        id_match = re.search(r'"id":\s*"([^"]+)"', item_str)
        name_match = re.search(r'"name":\s*"([^"]+)"', item_str)
        type_match = re.search(r'"type":\s*"([^"]+)"', item_str)
        source_match = re.search(r'"source":\s*"([^"]+)"', item_str)
        year_match = re.search(r'"year":\s*(\d+)', item_str)
        link_match = re.search(r'"link":\s*"([^"]+)"', item_str)
        description_match = re.search(r'"description":\s*"([^"]+)"', item_str)
        openSource_match = re.search(r'"openSource":\s*(true|false)', item_str)
        
        if not all([id_match, name_match, type_match, source_match, year_match, link_match, description_match, openSource_match]):
            print(f"跳过不完整的数据项 {i+1}")
            continue
        
        item_data = {
            'id': id_match.group(1),
            'name': name_match.group(1),
            'type': type_match.group(1),
            'source': source_match.group(1),
            'year': int(year_match.group(1)),
            'link': link_match.group(1),
            'description': description_match.group(1),
            'openSource': openSource_match.group(1) == 'true'
        }
        
        # 获取增强标签
        enhanced_tags = get_enhanced_tags(
            item_data['name'],
            item_data['description'],
            item_data['source'],
            item_data['year'],
            item_data['type']
        )
        
        # 更新统计
        for cat in enhanced_tags['categories']:
            stats['categories'][cat] = stats['categories'].get(cat, 0) + 1
        for dom in enhanced_tags['domains']:
            stats['domains'][dom] = stats['domains'].get(dom, 0) + 1
        for tech in enhanced_tags['techniques']:
            stats['techniques'][tech] = stats['techniques'].get(tech, 0) + 1
        for lang in enhanced_tags['languages']:
            stats['languages'][lang] = stats['languages'].get(lang, 0) + 1
        
        # 创建新项目
        enhanced_item = f"""  {{
    id: "{item_data['id']}",
    name: "{item_data['name'].replace('"', '\\"')}",
    type: "{item_data['type']}",
    source: "{item_data['source']}",
    year: {item_data['year']},
    link: "{item_data['link']}",
    category: {json.dumps(enhanced_tags['categories'], ensure_ascii=False)},
    domain: {json.dumps(enhanced_tags['domains'], ensure_ascii=False)},
    technique: {json.dumps(enhanced_tags['techniques'], ensure_ascii=False)},
    language: {json.dumps(enhanced_tags['languages'], ensure_ascii=False)},
    openSource: {str(item_data['openSource']).lower()},
    description: "{item_data['description'].replace('"', '\\"')}"
  }}"""
        
        enhanced_items.append(enhanced_item)
        
        if (i + 1) % 100 == 0:
            print(f"已处理 {i + 1} 项...")
    
    # 生成新的数据文件
    new_content = """import { FuzzingItem } from "@/types";

export const fuzzingData: FuzzingItem[] = [
""" + ',\n'.join(enhanced_items) + "\n];\n"
    
    # 写入新文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f"增强数据已保存到 {output_path}")
    
    # 打印统计信息
    print(f"\n=== 标签统计 ===")
    
    def print_stats(stats_dict, name, limit=12):
        print(f"\n{name} (前{limit}个):")
        sorted_items = sorted(stats_dict.items(), key=lambda x: x[1], reverse=True)[:limit]
        for item, count in sorted_items:
            print(f"  {item}: {count}")
    
    print_stats(stats['categories'], "分类标签")
    print_stats(stats['domains'], "领域标签")
    print_stats(stats['techniques'], "技术标签")
    print_stats(stats['languages'], "语言标签")
    
    return True

if __name__ == '__main__':
    input_file = 'data/fuzzingData.ts'
    output_file = 'data/fuzzingData_enhanced.ts'
    
    success = process_data_file(input_file, output_file)
    
    if success:
        print(f"\n=== 处理完成 ===")
        print(f"原始文件: {input_file}")
        print(f"增强文件: {output_file}")
        print("请检查增强文件，确认无误后替换原始文件")
    else:
        print("处理失败")