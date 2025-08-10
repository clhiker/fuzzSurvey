#!/usr/bin/env python3
import re

def enhance_existing_tags(text: str):
    """
    增强现有的标签文本
    """
    # 改进分类标签
    category_replacements = {
        'Fuzz-based': 'mutation-based',
        'Coverage-based': 'coverage-guided',
        'Mutation': 'mutation-based',
        'Coverage': 'coverage-guided',
        'Grammar': 'grammar-based',
        'Symbolic': 'symbolic-execution',
        'Hybrid': 'hybrid',
        'Differential': 'differential',
        'Machine': 'machine-learning',
        'Learning': 'machine-learning',
        'Neural': 'machine-learning',
        'AI': 'machine-learning',
        'LLM': 'large-language-model',
        'GPT': 'large-language-model',
        'Generation': 'generation-based',
        'Black': 'black-box',
        'White': 'white-box',
        'Gray': 'gray-box',
        'Concolic': 'concolic',
        'Directed': 'directed',
        'Evolutionary': 'evolutionary',
        'Adaptive': 'adaptive',
        'Systematic': 'systematic',
        'Runtime': 'runtime',
        'Static': 'static',
        'Automated': 'automated-testing'
    }
    
    # 改进领域标签
    domain_replacements = {
        'Binary': 'binary-analysis',
        'Api': 'web',
        'Kernel': 'kernel',
        'Web': 'web',
        'Compiler': 'compiler',
        'Database': 'database',
        'Network': 'network',
        'IoT': 'iot',
        'Android': 'android',
        'Crypto': 'crypto',
        'Hardware': 'hardware',
        'Virtualization': 'virtualization',
        'File': 'file-system',
        'Memory': 'memory',
        'Security': 'security',
        'Distributed': 'distributed',
        'Mobile': 'mobile',
        'Cloud': 'cloud',
        'Blockchain': 'blockchain',
        'AI': 'ai/ml',
        'ML': 'ai/ml',
        'AI/ML': 'ai/ml'
    }
    
    # 改进技术标签
    technique_replacements = {
        'Mutation': 'mutation-strategy',
        'Instrumentation': 'instrumentation',
        'Sanitizers': 'sanitizers',
        'Taint': 'taint-analysis',
        'Constraint': 'constraint-solving',
        'Coverage': 'coverage-analysis',
        'Crash': 'crash-analysis',
        'Vulnerability': 'vulnerability-detection',
        'Performance': 'performance-optimization',
        'Scalability': 'scalability',
        'Bug': 'bug-reproduction',
        'Seed': 'seed-selection',
        'Edge': 'edge-coverage',
        'Path': 'path-coverage',
        'Branch': 'branch-coverage',
        'Grammar': 'grammar-inference',
        'Neural': 'neural-network',
        'Network': 'network',
        'Gradient': 'gradient-descent',
        'Genetic': 'genetic-algorithm',
        'Feedback': 'feedback-driven',
        'Large': 'large-language-model',
        'Language': 'large-language-model'
    }
    
    # 改进语言标签
    language_replacements = {
        'C': 'C',
        'C++': 'C++',
        'Python': 'Python',
        'Java': 'Java',
        'JavaScript': 'JavaScript',
        'JS': 'JavaScript',
        'Rust': 'Rust',
        'Go': 'Go',
        'Swift': 'Swift',
        'Kotlin': 'Kotlin',
        'TypeScript': 'TypeScript',
        'TS': 'TypeScript',
        'Assembly': 'Assembly',
        'ASM': 'Assembly',
        'Verilog': 'Verilog',
        'WASM': 'WebAssembly',
        'WebAssembly': 'WebAssembly'
    }
    
    # 应用替换
    for old, new in category_replacements.items():
        text = re.sub(rf'\b{old}\b', new, text, flags=re.IGNORECASE)
    
    for old, new in domain_replacements.items():
        text = re.sub(rf'\b{old}\b', new, text, flags=re.IGNORECASE)
    
    for old, new in technique_replacements.items():
        text = re.sub(rf'\b{old}\b', new, text, flags=re.IGNORECASE)
    
    for old, new in language_replacements.items():
        text = re.sub(rf'\b{old}\b', new, text, flags=re.IGNORECASE)
    
    return text

def process_line_by_line(input_path: str, output_path: str):
    """
    逐行处理文件，增强标签
    """
    print("开始逐行增强标签...")
    
    with open(input_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    
    enhanced_lines = []
    processed_papers = 0
    
    for line in lines:
        if 'category:' in line or 'domain:' in line or 'technique:' in line or 'language:':
            # 增强标签行
            enhanced_line = enhance_existing_tags(line)
            enhanced_lines.append(enhanced_line)
            
            if 'category:' in line:
                processed_papers += 1
                if processed_papers % 100 == 0:
                    print(f"已处理 {processed_papers} 篇论文...")
        else:
            enhanced_lines.append(line)
    
    # 写入新文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.writelines(enhanced_lines)
    
    print(f"标签增强完成！共处理 {processed_papers} 篇论文")
    print(f"增强文件已保存到 {output_path}")
    
    return processed_papers

def smart_tag_enhancement(input_path: str, output_path: str):
    """
    智能标签增强：基于论文标题和描述推断更准确的标签
    """
    print("开始智能标签增强...")
    
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取每个数据块
    paper_blocks = re.split(r'(?=\s*{)', content)
    enhanced_blocks = []
    processed_count = 0
    
    for block in paper_blocks:
        if not block.strip() or block.strip().startswith('import') or block.strip().startswith('export'):
            enhanced_blocks.append(block)
            continue
        
        # 提取标题和描述
        name_match = re.search(r'"name":\s*"([^"]+)"', block)
        desc_match = re.search(r'"description":\s*"([^"]+)"', block)
        
        if name_match and desc_match:
            name = name_match.group(1)
            description = desc_match.group(1)
            full_text = f"{name} {description}".lower()
            
            # 智能推断标签
            new_category = []
            new_domain = []
            new_technique = []
            
            # 基于标题内容推断分类
            if any(word in full_text for word in ['fuzz', 'afl', 'honggfuzz', 'mutation']):
                new_category.append('mutation-based')
            if any(word in full_text for word in ['coverage', 'guided', 'branch']):
                new_category.append('coverage-guided')
            if any(word in full_text for word in ['grammar', 'syntactic', 'generation']):
                new_category.append('grammar-based')
            if any(word in full_text for word in ['symbolic', 'execution', 'constraint']):
                new_category.append('symbolic-execution')
            if any(word in full_text for word in ['machine', 'learning', 'neural', 'ai', 'llm']):
                new_category.append('machine-learning')
            if any(word in full_text for word in ['differential', 'comparison']):
                new_category.append('differential')
            if any(word in full_text for word in ['directed', 'target', 'goal']):
                new_category.append('directed')
            
            # 基于标题内容推断领域
            if any(word in full_text for word in ['kernel', 'os', 'driver']):
                new_domain.append('kernel')
            elif any(word in full_text for word in ['web', 'http', 'api', 'rest']):
                new_domain.append('web')
            elif any(word in full_text for word in ['compiler', 'compilation', 'llvm']):
                new_domain.append('compiler')
            elif any(word in full_text for word in ['javascript', 'js', 'browser']):
                new_domain.append('javascript')
            elif any(word in full_text for word in ['android', 'apk']):
                new_domain.append('android')
            elif any(word in full_text for word in ['network', 'protocol']):
                new_domain.append('network')
            elif any(word in full_text for word in ['iot', 'embedded']):
                new_domain.append('iot')
            elif any(word in full_text for word in ['crypto', 'cryptography']):
                new_domain.append('crypto')
            elif any(word in full_text for word in ['hardware', 'cpu', 'fpga']):
                new_domain.append('hardware')
            elif any(word in full_text for word in ['database', 'sql']):
                new_domain.append('database')
            elif any(word in full_text for word in ['ai', 'ml', 'neural', 'machine']):
                new_domain.append('ai/ml')
            else:
                new_domain.append('binary-analysis')
            
            # 基于标题内容推断技术
            if any(word in full_text for word in ['instrumentation', 'probe']):
                new_technique.append('instrumentation')
            elif any(word in full_text for word in ['sanitizer', 'asan', 'ubsan']):
                new_technique.append('sanitizers')
            elif any(word in full_text for word in ['taint', 'flow']):
                new_technique.append('taint-analysis')
            elif any(word in full_text for word in ['constraint', 'smt', 'z3']):
                new_technique.append('constraint-solving')
            elif any(word in full_text for word in ['seed', 'selection']):
                new_technique.append('seed-selection')
            elif any(word in full_text for word in ['crash', 'triage']):
                new_technique.append('crash-analysis')
            elif any(word in full_text for word in ['performance', 'optimization']):
                new_technique.append('performance-optimization')
            elif any(word in full_text for word in ['scalability', 'parallel']):
                new_technique.append('scalability')
            elif any(word in full_text for word in ['neural', 'network']):
                new_technique.append('neural-network')
            elif any(word in full_text for word in ['llm', 'large', 'language']):
                new_technique.append('large-language-model')
            elif any(word in full_text for word in ['gradient', 'descent']):
                new_technique.append('gradient-descent')
            elif any(word in full_text for word in ['genetic', 'evolution']):
                new_technique.append('genetic-algorithm')
            else:
                new_technique.append('mutation-strategy')
            
            # 如果有推断出的新标签，更新数据块
            if new_category or new_domain or new_technique:
                # 替换现有的category数组
                if new_category:
                    category_str = '["' + '", "'.join(new_category) + '"]'
                    block = re.sub(r'"category":\s*\[[^\]]*\]', f'"category": {category_str}', block)
                
                # 替换现有的domain数组
                if new_domain:
                    domain_str = '["' + '", "'.join(new_domain) + '"]'
                    block = re.sub(r'"domain":\s*\[[^\]]*\]', f'"domain": {domain_str}', block)
                
                # 替换现有的technique数组
                if new_technique:
                    technique_str = '["' + '", "'.join(new_technique) + '"]'
                    block = re.sub(r'"technique":\s*\[[^\]]*\]', f'"technique": {technique_str}', block)
                
                processed_count += 1
            
            enhanced_blocks.append(block)
        else:
            enhanced_blocks.append(block)
    
    # 重新组合内容
    enhanced_content = ''.join(enhanced_blocks)
    
    # 写入文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(enhanced_content)
    
    print(f"智能标签增强完成！共处理 {processed_count} 篇论文")
    print(f"增强文件已保存到 {output_path}")
    
    return processed_count

def main():
    """
    主函数
    """
    input_file = 'data/fuzzingData.ts'
    intermediate_file = 'data/fuzzingData_intermediate.ts'
    output_file = 'data/fuzzingData_smart_enhanced.ts'
    
    print("=== 论文标签智能增强 ===")
    
    # 第一步：简单的标签名称改进
    processed_papers = process_line_by_line(input_file, intermediate_file)
    
    print(f"\n第一步完成：改进了 {processed_papers} 篇论文的基础标签")
    
    # 第二步：智能标签推断
    enhanced_papers = smart_tag_enhancement(intermediate_file, output_file)
    
    print(f"\n第二步完成：智能推断了 {enhanced_papers} 篇论文的高级标签")
    
    # 验证结果
    print(f"\n=== 验证结果 ===")
    print(f"原始文件: {input_file}")
    print(f"最终文件: {output_file}")
    print(f"处理论文数: {enhanced_papers}")
    
    # 检查新标签的分布
    if enhanced_papers > 0:
        with open(output_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 统计各种新标签的出现频率
        new_tags = {
            'machine-learning': content.count('machine-learning'),
            'large-language-model': content.count('large-language-model'),
            'kernel': content.count('kernel'),
            'web': content.count('web'),
            'compiler': content.count('compiler'),
            'neural-network': content.count('neural-network'),
            'instrumentation': content.count('instrumentation'),
            'seed-selection': content.count('seed-selection'),
            'crash-analysis': content.count('crash-analysis'),
            'performance-optimization': content.count('performance-optimization')
        }
        
        print(f"\n=== 新标签分布 ===")
        for tag, count in sorted(new_tags.items(), key=lambda x: x[1], reverse=True):
            if count > 0:
                print(f"{tag}: {count} 篇论文")
    
    print(f"\n=== 增强完成 ===")
    print("请检查生成的文件，确认无误后替换原始文件")

if __name__ == '__main__':
    main()