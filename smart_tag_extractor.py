#!/usr/bin/env python3
"""
智能标签提取脚本：通过论文摘要和名称提炼准确的标签
"""

import re
import json
from typing import List, Set, Dict, Tuple
from collections import defaultdict

class SmartTagExtractor:
    def __init__(self):
        # 定义标签规则和关键词映射
        self.category_keywords = {
            "mutation-based": [
                "mutation", "mutational", "mutate", "mutating", "fuzz", "afl", "libfuzzer"
            ],
            "coverage-guided": [
                "coverage", "guided", "feedback", "coverage-guided", "edge coverage",
                "branch coverage", "path coverage", "code coverage"
            ],
            "grammar-based": [
                "grammar", "syntax", "parsing", "parser", "grammar-based", "syntactic"
            ],
            "symbolic-execution": [
                "symbolic", "symbolic execution", "concolic", "constraint solving",
                "smt", "z3", "path constraint"
            ],
            "black-box": [
                "black-box", "black box", "without source", "no instrumentation",
                "binary-only", "closed-source"
            ],
            "white-box": [
                "white-box", "white box", "source code", "instrumentation",
                "compile-time", "static analysis"
            ],
            "gray-box": [
                "gray-box", "gray box", "hybrid", "partial", "lightweight"
            ],
            "machine-learning": [
                "machine learning", "ml", "neural network", "deep learning",
                "reinforcement learning", "ai", "artificial intelligence",
                "neural", "deep", "learning", " lstm", "transformer", "llm"
            ],
            "directed": [
                "directed", "targeted", "goal-directed", "specific target",
                "goal-oriented", "focus on"
            ],
            "hybrid": [
                "hybrid", "combined", "multi approach", "multiple techniques",
                "mix of", "integrated"
            ]
        }
        
        self.domain_keywords = {
            "binary-analysis": [
                "binary", "executable", "elf", "pe", "binary analysis",
                "binary program", "native code"
            ],
            "web": [
                "web", "http", "api", "rest", "graphql", "web application",
                "browser", "javascript", "typescript", "web service"
            ],
            "blockchain": [
                "blockchain", "smart contract", "ethereum", "solidity",
                "cryptocurrency", "bitcoin", "defi", "nft"
            ],
            "kernel": [
                "kernel", "driver", "operating system", "os", "system call",
                "device driver", "kernel module"
            ],
            "network": [
                "network", "protocol", "packet", "tcp", "udp", "socket",
                "network protocol", "communication"
            ],
            "iot": [
                "iot", "internet of things", "embedded", "firmware",
                "device", "sensor", "microcontroller"
            ],
            "android": [
                "android", "mobile", "apk", "dalvik", "android application",
                "mobile app"
            ],
            "compiler": [
                "compiler", "compilation", "llvm", "gcc", "clang",
                "optimization", "static analysis"
            ],
            "database": [
                "database", "sql", "query", "dbms", "transaction",
                "data management"
            ],
            "hardware": [
                "hardware", "circuit", "hdl", "verilog", "vhdl",
                "fpga", "asic", "chip"
            ],
            "crypto": [
                "cryptographic", "encryption", "cryptography", "crypto",
                "cipher", "cryptanalysis"
            ]
        }
        
        self.technique_keywords = {
            "mutation-based": [
                "mutation", "bitflip", "arithmetic", "havoc", "deterministic",
                "random mutation", "genetic algorithm"
            ],
            "machine-learning": [
                "machine learning", "neural network", "deep learning",
                "reinforcement learning", "gradient", "model", "training"
            ],
            "grammar-based": [
                "grammar", "syntax", "parsing", "grammar-guided",
                "language specification", "formal grammar"
            ],
            "symbolic-execution": [
                "symbolic execution", "concolic execution", "symbolic",
                "path exploration", "constraint solving"
            ],
            "differential": [
                "differential", "comparison", "differencing", "differential testing",
                "oracle-based"
            ],
            "hybrid": [
                "hybrid", "combined", "multi", "integrated approach",
                "combination of"
            ],
            "llm-based": [
                "llm", "large language model", "gpt", "transformer",
                "language model", "generative ai"
            ],
            "instrumentation": [
                "instrumentation", "compile-time", "runtime", "probe",
                "hook", "trace"
            ],
            "sanitizers": [
                "sanitizer", "address sanitizer", "memory sanitizer",
                "undefined behavior", "ubsan"
            ],
            "concolic": [
                "concolic", "concrete and symbolic", "mixed execution",
                "symbolic-concrete"
            ]
        }

    def extract_tags_from_text(self, text: str, keyword_map: Dict[str, List[str]]) -> Set[str]:
        """从文本中提取标签"""
        text_lower = text.lower()
        found_tags = set()
        
        for tag, keywords in keyword_map.items():
            for keyword in keywords:
                if keyword in text_lower:
                    found_tags.add(tag)
                    break  # 找到一个匹配即可
        
        return found_tags

    def refine_categories(self, name: str, description: str, current_categories: List[str]) -> List[str]:
        """优化类别标签"""
        text = f"{name} {description}"
        
        # 从文本中提取候选标签
        candidate_tags = self.extract_tags_from_text(text, self.category_keywords)
        
        # 特殊规则处理
        if "symbolic" in text.lower() and "concolic" in text.lower():
            candidate_tags.add("symbolic-execution")
        
        # 如果没有提取到标签，保留原有标签（但要去掉过多使用的mutation-based）
        if not candidate_tags:
            refined = [cat for cat in current_categories if cat != "mutation-based"]
            if not refined:  # 如果去掉了mutation-based后没有其他标签
                return ["mutation-based"]  # 保留一个作为默认
            return refined
        
        # 优先级规则：某些标签更重要
        priority_order = [
            "symbolic-execution", "grammar-based", "machine-learning", 
            "coverage-guided", "directed", "hybrid", "gray-box", 
            "white-box", "black-box", "mutation-based"
        ]
        
        # 按优先级排序
        sorted_tags = []
        for tag in priority_order:
            if tag in candidate_tags:
                sorted_tags.append(tag)
                candidate_tags.remove(tag)
        
        # 添加剩余的候选标签
        sorted_tags.extend(sorted(candidate_tags))
        
        # 限制标签数量（最多3个）
        return sorted_tags[:3]

    def refine_domains(self, name: str, description: str, current_domains: List[str]) -> List[str]:
        """优化领域标签"""
        text = f"{name} {description}"
        
        candidate_tags = self.extract_tags_from_text(text, self.domain_keywords)
        
        # 如果没有提取到标签，检查源信息
        if not candidate_tags:
            source_lower = description.lower()
            if "kernel" in source_lower or "driver" in source_lower:
                candidate_tags.add("kernel")
            elif "web" in source_lower or "api" in source_lower:
                candidate_tags.add("web")
            elif "mobile" in source_lower or "android" in source_lower:
                candidate_tags.add("android")
        
        # 如果还是没有，保留原有标签
        if not candidate_tags:
            return current_domains
        
        # 限制标签数量（最多2个）
        return list(candidate_tags)[:2]

    def refine_techniques(self, name: str, description: str, current_techniques: List[str]) -> List[str]:
        """优化技术标签"""
        text = f"{name} {description}"
        
        candidate_tags = self.extract_tags_from_text(text, self.technique_keywords)
        
        # 特殊规则处理
        if "coverage" in text.lower() and "guided" in text.lower():
            candidate_tags.add("coverage-guided")
        
        # 如果没有提取到标签，保留原有标签
        if not candidate_tags:
            return current_techniques
        
        # 限制标签数量（最多3个）
        return list(candidate_tags)[:3]

    def process_paper(self, paper_data: Dict) -> Dict:
        """处理单个论文数据"""
        name = paper_data.get('name', '')
        description = paper_data.get('description', '')
        
        # 优化各类标签
        refined_categories = self.refine_categories(
            name, description, paper_data.get('category', [])
        )
        refined_domains = self.refine_domains(
            name, description, paper_data.get('domain', [])
        )
        refined_techniques = self.refine_techniques(
            name, description, paper_data.get('technique', [])
        )
        
        # 创建优化后的论文数据
        refined_paper = paper_data.copy()
        refined_paper['category'] = refined_categories
        refined_paper['domain'] = refined_domains
        refined_paper['technique'] = refined_techniques
        
        return refined_paper

    def process_data_file(self, input_file: str, output_file: str):
        """处理整个数据文件"""
        print(f"开始处理数据文件: {input_file}")
        
        with open(input_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 找到数据数组的开始位置
        start_marker = 'export const fuzzingData: FuzzingItem[] = ['
        start_idx = content.find(start_marker)
        
        if start_idx == -1:
            print("未找到数据数组起始标记")
            return []
        
        start_idx += len(start_marker) - 1  # 指向第一个 [
        
        # 找到匹配的结束括号
        bracket_count = 0
        for i in range(start_idx, len(content)):
            if content[i] == '[':
                bracket_count += 1
            elif content[i] == ']':
                bracket_count -= 1
                if bracket_count == 0:
                    end_idx = i
                    break
        
        if bracket_count != 0:
            print("未找到匹配的结束括号")
            return []
        
        # 提取数组内容
        array_content = content[start_idx:end_idx + 1]
        
        # 使用正则表达式提取对象
        data = self.extract_objects_from_array(array_content)
        
        print(f"成功提取数据，共 {len(data)} 条记录")
        return data

    def extract_objects_from_array(self, array_content: str) -> List[Dict]:
        """从数组内容中提取对象"""
        print("开始提取对象...")
        
        # 去掉最外层的 []
        inner_content = array_content.strip()[1:-1].strip()
        
        objects = []
        current_obj = ""
        brace_count = 0
        in_string = False
        escape_next = False
        
        i = 0
        while i < len(inner_content):
            char = inner_content[i]
            
            if escape_next:
                current_obj += char
                escape_next = False
                i += 1
                continue
            
            if char == '\\':
                current_obj += char
                escape_next = True
                i += 1
                continue
            
            if char == '"' and not escape_next:
                in_string = not in_string
                current_obj += char
                i += 1
                continue
            
            if not in_string:
                if char == '{':
                    if brace_count == 0 and current_obj.strip():
                        # 开始新对象，先处理之前的空内容
                        pass
                    brace_count += 1
                    current_obj += char
                elif char == '}':
                    brace_count -= 1
                    current_obj += char
                    if brace_count == 0:
                        # 对象结束
                        obj_str = current_obj.strip()
                        try:
                            # 转换JavaScript对象为Python字典
                            obj_str_clean = obj_str.replace('true', 'True').replace('false', 'False').replace('null', 'None')
                            obj = eval(obj_str_clean)
                            objects.append(obj)
                        except Exception as e:
                            print(f"解析对象失败: {e}")
                            print(f"对象字符串: {obj_str[:100]}...")
                        current_obj = ""
                else:
                    current_obj += char
            else:
                current_obj += char
            
            i += 1
        
        print(f"提取了 {len(objects)} 个对象")
        return objects

    def extract_data_with_regex(self, content: str) -> List[Dict]:
        """使用正则表达式提取数据"""
        print("使用正则表达式提取数据...")
        
        # 匹配单个对象
        pattern = r'\{[^}]*"id"[^}]*"name"[^}]*"type"[^}]*\}'
        matches = re.findall(pattern, content, re.DOTALL)
        
        data = []
        for match in matches:
            try:
                # 将JavaScript对象转换为Python字典
                obj_str = match.replace('true', 'True').replace('false', 'False').replace('null', 'None')
                obj = eval(obj_str)
                data.append(obj)
            except Exception as e:
                print(f"解析对象时出错: {e}")
                continue
        
        print(f"通过正则表达式提取了 {len(data)} 条数据")
        return data

    def generate_output_file(self, output_file: str, data: List[Dict]):
        """生成输出文件"""
        import json
        
        # 生成TypeScript格式的数据文件
        ts_content = '''import { FuzzingItem } from "@/types";

export const fuzzingData: FuzzingItem[] = [
'''
        
        for i, item in enumerate(data):
            if i > 0:
                ts_content += ',\n'
            ts_content += '  {\n'
            
            # 按固定顺序输出字段
            fields_order = ['id', 'name', 'type', 'source', 'year', 'link', 'category', 'domain', 'technique', 'language', 'openSource', 'description']
            
            for field in fields_order:
                if field in item:
                    value = item[field]
                    if isinstance(value, str):
                        ts_content += f'    "{field}": "{value}"'
                    elif isinstance(value, bool):
                        ts_content += f'    "{field}": {str(value).lower()}'
                    elif isinstance(value, list):
                        # 处理数组
                        items = []
                        for list_item in value:
                            if isinstance(list_item, str):
                                items.append(f'"{list_item}"')
                            else:
                                items.append(str(list_item))
                        ts_content += f'    "{field}": [{", ".join(items)}]'
                    elif isinstance(value, int):
                        ts_content += f'    "{field}": {value}'
                    else:
                        ts_content += f'    "{field}": "{str(value)}"'
                    
                    if field != fields_order[-1]:
                        ts_content += ','
                    ts_content += '\n'
            
            ts_content += '  }'
        
        ts_content += '\n];\n'
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(ts_content)

def main():
    extractor = SmartTagExtractor()
    
    # 处理数据文件
    input_file = 'data/fuzzingData.ts'
    output_file = 'data/fuzzingData_refined.ts'
    
    # 提取数据
    data = extractor.process_data_file(input_file, output_file)
    
    if not data:
        print("未能提取到数据，退出处理")
        return
    
    # 处理每条数据
    refined_data = []
    for i, item in enumerate(data):
        if i % 100 == 0:
            print(f"处理进度: {i}/{len(data)}")
        
        try:
            refined_item = extractor.process_paper(item)
            refined_data.append(refined_item)
        except Exception as e:
            print(f"处理第 {i} 条数据时出错: {e}")
            refined_data.append(item)  # 保留原数据
    
    # 生成输出文件
    extractor.generate_output_file(output_file, refined_data)
    
    print(f"处理完成！结果已保存到: {output_file}")
    
    # 显示一些统计信息
    print(f"\n=== 处理结果统计 ===")
    print(f"总数据条数: {len(refined_data)}")
    
    # 统计标签分布
    category_counter = defaultdict(int)
    domain_counter = defaultdict(int)
    technique_counter = defaultdict(int)
    
    for item in refined_data:
        for cat in item.get('category', []):
            category_counter[cat] += 1
        for dom in item.get('domain', []):
            domain_counter[dom] += 1
        for tech in item.get('technique', []):
            technique_counter[tech] += 1
    
    print(f"\nCategory标签分布:")
    for cat, count in sorted(category_counter.items(), key=lambda x: x[1], reverse=True):
        print(f"  {cat}: {count}")
    
    print(f"\nDomain标签分布:")
    for dom, count in sorted(domain_counter.items(), key=lambda x: x[1], reverse=True):
        print(f"  {dom}: {count}")
    
    print(f"\nTechnique标签分布:")
    for tech, count in sorted(technique_counter.items(), key=lambda x: x[1], reverse=True):
        print(f"  {tech}: {count}")

if __name__ == "__main__":
    main()