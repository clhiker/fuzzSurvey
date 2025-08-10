#!/usr/bin/env python3
import re

def clean_and_standardize_tags(input_path: str, output_path: str):
    """
    清理和标准化标签，确保标签格式一致且准确
    """
    print("开始清理和标准化标签...")
    
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 修复字段名（有些language被错误替换为large-language-model）
    content = re.sub(r'large-language-model:', 'language:', content)
    
    # 清理标签中的重复后缀
    def clean_tag_string(tag_str):
        # 移除重复的 -based 后缀
        tag_str = re.sub(r'-based-based', '-based', tag_str)
        tag_str = re.sub(r'-analysis', 'analysis', tag_str)
        tag_str = re.sub(r'Analysis', 'analysis', tag_str)
        tag_str = re.sub(r'C\+\+', 'C++', tag_str)
        tag_str = re.sub(r'binary-analysis analysis', 'binary-analysis', tag_str)
        return tag_str
    
    # 应用清理到所有标签数组
    content = re.sub(
        r'"category":\s*(\[[^\]]+\])',
        lambda m: '"category": ' + clean_tag_string(m.group(1)),
        content
    )
    
    content = re.sub(
        r'"domain":\s*(\[[^\]]+\])',
        lambda m: '"domain": ' + clean_tag_string(m.group(1)),
        content
    )
    
    content = re.sub(
        r'"technique":\s*(\[[^\]]+\])',
        lambda m: '"technique": ' + clean_tag_string(m.group(1)),
        content
    )
    
    content = re.sub(
        r'"language":\s*(\[[^\]]+\])',
        lambda m: '"language": ' + clean_tag_string(m.group(1)),
        content
    )
    
    # 标准化常见标签映射
    tag_mapping = {
        # 分类标签标准化
        'Fuzz-based': 'mutation-based',
        'Coverage-based': 'coverage-guided',
        'Mutation-based': 'mutation-based',
        'Coverage-guided': 'coverage-guided',
        'Grammar-based': 'grammar-based',
        'Symbolic-execution': 'symbolic-execution',
        'Hybrid': 'hybrid',
        'Differential': 'differential',
        'Machine-learning': 'machine-learning',
        'Learning': 'machine-learning',
        'Neural': 'machine-learning',
        'AI': 'machine-learning',
        'LLM': 'large-language-model',
        'GPT': 'large-language-model',
        'Generation-based': 'generation-based',
        'Black-box': 'black-box',
        'White-box': 'white-box',
        'Gray-box': 'gray-box',
        'Concolic': 'concolic',
        'Directed': 'directed',
        'Evolutionary': 'evolutionary',
        'Adaptive': 'adaptive',
        'Systematic': 'systematic',
        'Runtime': 'runtime',
        'Static': 'static',
        'Automated': 'automated-testing',
        
        # 领域标签标准化
        'Binary': 'binary-analysis',
        'Binary-analysis': 'binary-analysis',
        'Web': 'web',
        'Kernel': 'kernel',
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
        'AI/ML': 'ai/ml',
        'AI': 'ai/ml',
        'ML': 'ai/ml',
        
        # 技术标签标准化
        'Mutation': 'mutation-strategy',
        'Mutation-based': 'mutation-strategy',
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
    
    # 应用标签映射
    for old_tag, new_tag in tag_mapping.items():
        # 在标签数组内部替换
        content = re.sub(
            rf'"{old_tag}"',
            f'"{new_tag}"',
            content
        )
    
    # 写入清理后的文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"标签清理和标准化完成！")
    print(f"清理后文件: {output_path}")
    
    return True

def add_intelligent_tags(input_path: str, output_path: str):
    """
    基于论文标题和描述智能添加缺失的重要标签
    """
    print("开始智能添加标签...")
    
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 分割成单独的论文块
    paper_blocks = re.split(r'(?=\s*{)', content)
    enhanced_blocks = []
    enhanced_count = 0
    
    for block in paper_blocks:
        if not block.strip() or block.strip().startswith('import') or block.strip().startswith('export'):
            enhanced_blocks.append(block)
            continue
        
        # 检查是否为论文
        if '"type": "Paper"' in block:
            # 提取标题和描述
            name_match = re.search(r'"name":\s*"([^"]+)"', block)
            desc_match = re.search(r'"description":\s*"([^"]+)"', block)
            
            if name_match and desc_match:
                name = name_match.group(1)
                description = desc_match.group(1)
                text = f"{name} {description}".lower()
                
                # 智能推断需要添加的标签
                tags_to_add = {
                    'categories': [],
                    'domains': [],
                    'techniques': []
                }
                
                # 检查是否包含machine-learning相关内容
                ml_keywords = ['machine', 'learning', 'neural', 'ai', 'llm', 'gpt', 'deep', 'model']
                if any(keyword in text for keyword in ml_keywords):
                    existing_categories = re.search(r'"category":\s*\[([^\]]*)\]', block)
                    if existing_categories:
                        existing_cats = existing_categories.group(1)
                        if 'machine-learning' not in existing_cats:
                            tags_to_add['categories'].append('machine-learning')
                        
                        if any(keyword in text for keyword in ['llm', 'large', 'language']):
                            existing_techniques = re.search(r'"technique":\s*\[([^\]]*)\]', block)
                            if existing_techniques and 'large-language-model' not in existing_techniques.group(1):
                                tags_to_add['techniques'].append('large-language-model')
                
                # 检查是否包含kernel相关内容
                if any(keyword in text for keyword in ['kernel', 'os', 'driver']):
                    existing_domains = re.search(r'"domain":\s*\[([^\]]*)\]', block)
                    if existing_domains and 'kernel' not in existing_domains.group(1):
                        tags_to_add['domains'].append('kernel')
                
                # 检查是否包含web相关内容
                if any(keyword in text for keyword in ['web', 'http', 'api', 'javascript', 'browser']):
                    existing_domains = re.search(r'"domain":\s*\[([^\]]*)\]', block)
                    if existing_domains and 'web' not in existing_domains.group(1):
                        tags_to_add['domains'].append('web')
                
                # 检查是否包含compiler相关内容
                if any(keyword in text for keyword in ['compiler', 'compilation', 'llvm']):
                    existing_domains = re.search(r'"domain":\s*\[([^\]]*)\]', block)
                    if existing_domains and 'compiler' not in existing_domains.group(1):
                        tags_to_add['domains'].append('compiler')
                
                # 添加缺失的标签
                if any(tags_to_add.values()):
                    enhanced_block = block
                    
                    # 添加缺失的分类标签
                    if tags_to_add['categories']:
                        category_match = re.search(r'("category":\s*\[)([^\]]*)(\])', enhanced_block)
                        if category_match:
                            for cat in tags_to_add['categories']:
                                if category_match.group(2):
                                    enhanced_block = enhanced_block.replace(
                                        category_match.group(0),
                                        category_match.group(1) + category_match.group(2) + ', "' + cat + '"' + category_match.group(3)
                                    )
                                else:
                                    enhanced_block = enhanced_block.replace(
                                        category_match.group(0),
                                        category_match.group(1) + '"' + cat + '"' + category_match.group(3)
                                    )
                    
                    # 添加缺失的领域标签
                    if tags_to_add['domains']:
                        domain_match = re.search(r'("domain":\s*\[)([^\]]*)(\])', enhanced_block)
                        if domain_match:
                            for domain in tags_to_add['domains']:
                                if domain_match.group(2):
                                    enhanced_block = enhanced_block.replace(
                                        domain_match.group(0),
                                        domain_match.group(1) + domain_match.group(2) + ', "' + domain + '"' + domain_match.group(3)
                                    )
                                else:
                                    enhanced_block = enhanced_block.replace(
                                        domain_match.group(0),
                                        domain_match.group(1) + '"' + domain + '"' + domain_match.group(3)
                                    )
                    
                    # 添加缺失的技术标签
                    if tags_to_add['techniques']:
                        technique_match = re.search(r'("technique":\s*\[)([^\]]*)(\])', enhanced_block)
                        if technique_match:
                            for tech in tags_to_add['techniques']:
                                if technique_match.group(2):
                                    enhanced_block = enhanced_block.replace(
                                        technique_match.group(0),
                                        technique_match.group(1) + technique_match.group(2) + ', "' + tech + '"' + technique_match.group(3)
                                    )
                                else:
                                    enhanced_block = enhanced_block.replace(
                                        technique_match.group(0),
                                        technique_match.group(1) + '"' + tech + '"' + technique_match.group(3)
                                    )
                    
                    enhanced_blocks.append(enhanced_block)
                    enhanced_count += 1
                else:
                    enhanced_blocks.append(block)
            else:
                enhanced_blocks.append(block)
        else:
            enhanced_blocks.append(block)
    
    # 重新组合内容
    enhanced_content = ''.join(enhanced_blocks)
    
    # 写入文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(enhanced_content)
    
    print(f"智能标签添加完成！共增强了 {enhanced_count} 篇论文")
    print(f"最终文件: {output_path}")
    
    return enhanced_count

def main():
    """
    主函数
    """
    input_file = 'data/fuzzingData.ts'
    cleaned_file = 'data/fuzzingData_cleaned.ts'
    enhanced_file = 'data/fuzzingData_final.ts'
    
    print("=== 论文标签智能重新标记 ===")
    
    # 第一步：清理和标准化现有标签
    clean_and_standardize_tags(input_file, cleaned_file)
    
    # 第二步：智能添加缺失的重要标签
    enhanced_count = add_intelligent_tags(cleaned_file, enhanced_file)
    
    print(f"\n=== 处理结果 ===")
    print(f"原始文件: {input_file}")
    print(f"清理后文件: {cleaned_file}")
    print(f"最终文件: {enhanced_file}")
    print(f"智能增强论文数: {enhanced_count}")
    
    # 验证最终文件
    print(f"\n=== 验证最终文件 ===")
    with open(enhanced_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 统计标签使用情况
    important_tags = [
        'machine-learning', 'large-language-model', 'kernel', 'web', 'compiler',
        'mutation-based', 'coverage-guided', 'symbolic-execution', 'grammar-based',
        'binary-analysis', 'instrumentation', 'neural-network', 'sanitizers'
    ]
    
    print("重要标签分布:")
    for tag in important_tags:
        count = content.count(f'"{tag}"')
        if count > 0:
            print(f"  {tag}: {count} 篇论文")
    
    # 检查文件完整性
    paper_count = content.count('"type": "Paper"')
    tool_count = content.count('"type": "Tool"')
    print(f"\n文件完整性检查:")
    print(f"  论文数量: {paper_count}")
    print(f"  工具数量: {tool_count}")
    print(f"  总项目数: {paper_count + tool_count}")
    
    print(f"\n=== 重新标记完成 ===")
    print("文件已准备好替换原始数据文件")

if __name__ == '__main__':
    main()