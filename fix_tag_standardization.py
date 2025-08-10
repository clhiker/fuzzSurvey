#!/usr/bin/env python3
import re

def standardize_tags(input_path: str, output_path: str):
    """
    标准化所有标签，确保筛选功能正常工作
    """
    print("开始标准化标签...")
    
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 定义标准化映射
    standardization_map = {
        # 分类标签标准化
        'Fuzz-based': 'mutation-based',
        'Coverage-based': 'coverage-guided',
        'Mutation-based': 'mutation-based',
        'Coverage-guided': 'coverage-guided',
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
        'Automated': 'automated-testing',
        'Fuzz': 'mutation-based',
        
        # 领域标签标准化
        'Binary': 'binary-analysis',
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
        'Api': 'web',
        'Binary Analysis': 'binary-analysis',
        'BinaryAnalysis': 'binary-analysis',
        
        # 技术标签标准化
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
        'Language': 'large-language-model',
        'Grammar Inference': 'grammar-inference'
    }
    
    # 处理每个标签数组
    def standardize_tag_array(match):
        if not match:
            return match.group(0)
        
        array_content = match.group(1)
        tags = re.findall(r'"([^"]+)"', array_content)
        
        # 标准化每个标签
        standardized_tags = []
        for tag in tags:
            # 去除前后空格
            clean_tag = tag.strip()
            # 查找标准化映射
            standardized_tag = standardization_map.get(clean_tag, clean_tag.lower().replace(' ', '-'))
            standardized_tags.append(standardized_tag)
        
        # 去重
        unique_tags = list(set(standardized_tags))
        
        # 重建数组字符串
        if unique_tags:
            tag_strings = [f'"{tag}"' for tag in sorted(unique_tags)]
            return f'[{", ".join(tag_strings)}]'
        else:
            return '["mutation-based"]'  # 默认标签
    
    # 应用标准化到所有标签字段
    content = re.sub(
        r'"category":\s*\[([^\]]*)\]',
        lambda m: '"category": ' + standardize_tag_array(m),
        content
    )
    
    content = re.sub(
        r'"domain":\s*\[([^\]]*)\]',
        lambda m: '"domain": ' + standardize_tag_array(m),
        content
    )
    
    content = re.sub(
        r'"technique":\s*\[([^\]]*)\]',
        lambda m: '"technique": ' + standardize_tag_array(m),
        content
    )
    
    # 写入标准化后的文件
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"标签标准化完成！")
    print(f"输出文件: {output_path}")
    
    return True

def verify_standardization(input_path: str):
    """
    验证标准化结果
    """
    print(f"\n=== 验证标准化结果 ===")
    
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 统计标准化后的标签分布
    tag_counts = {}
    target_tags = [
        'mutation-based', 'coverage-guided', 'machine-learning', 'large-language-model',
        'binary-analysis', 'web', 'kernel', 'compiler',
        'instrumentation', 'neural-network', 'grammar-inference'
    ]
    
    for tag in target_tags:
        count = content.count(f'"{tag}"')
        if count > 0:
            tag_counts[tag] = count
            print(f"  {tag}: {count} 次")
    
    # 验证论文总数
    paper_count = content.count('"type": "Paper"')
    tool_count = content.count('"type": "Tool"')
    print(f"\n  论文总数: {paper_count}")
    print(f"  工具总数: {tool_count}")
    print(f"  总项目数: {paper_count + tool_count}")
    
    # 检查剩余的非标准化标签
    non_standard_patterns = [
        r'"[A-Z][a-z]+ "',  # 首字母大写的标签
        r'"[A-Z]+ "',       # 全大写的标签
        r'"\w+ \w+"',       # 包含空格的标签
    ]
    
    print(f"\n=== 检查可能的非标准化标签 ===")
    for pattern in non_standard_patterns:
        matches = re.findall(pattern, content)
        if matches:
            # 去重
            unique_matches = list(set(matches))
            print(f"  模式 '{pattern}': {unique_matches[:5]}")
    
    return tag_counts

def main():
    """
    主函数
    """
    input_file = 'data/fuzzingData.ts'
    output_file = 'data/fuzzingData_standardized.ts'
    
    print("=== 论文标签标准化修复 ===")
    
    # 创建备份
    import shutil
    shutil.copy2(input_file, input_file + '.backup')
    print(f"已创建备份: {input_file}.backup")
    
    # 标准化标签
    standardize_tags(input_file, output_file)
    
    # 验证结果
    tag_counts = verify_standardization(output_file)
    
    # 测试构建
    print(f"\n=== 测试构建 ===")
    import subprocess
    import sys
    
    # 临时替换文件进行构建测试
    try:
        shutil.copy2(output_file, input_file)
        result = subprocess.run(['npm', 'build'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ 构建成功！")
        else:
            print("❌ 构建失败!")
            print(result.stderr)
            # 恢复备份
            shutil.copy2(input_file + '.backup', input_file)
            return False
    except Exception as e:
        print(f"❌ 构建测试出错: {e}")
        # 恢复备份
        shutil.copy2(input_file + '.backup', input_file)
        return False
    
    print(f"\n=== 修复完成 ===")
    print(f"原始文件: {input_file}")
    print(f"标准化文件: {output_file}")
    print(f"备份文件: {input_file}.backup")
    
    if tag_counts:
        print(f"\n=== 主要标签分布 ===")
        for tag, count in sorted(tag_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"  {tag}: {count} 篇论文")
    
    print(f"\n现在标签筛选功能应该可以正常工作了！")
    print("选择一个标签后，返回的论文将真正包含该标签。")
    
    return True

if __name__ == '__main__':
    success = main()
    if success:
        print("\n🎉 标签标准化修复成功！")
    else:
        print("\n❌ 标签标准化修复失败！")