#!/usr/bin/env python3
"""
Comprehensive tag standardization script for fuzzing data
Fixes capitalization, naming consistency, and formatting issues
"""

import json
import re
from typing import Dict, List, Set, Any
from collections import defaultdict

def load_fuzzing_data() -> List[Dict]:
    """Load fuzzing data from TypeScript file"""
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract the array from the TypeScript file
    start = content.find('[')
    end = content.rfind(']') + 1
    if start == -1 or end == 0:
        raise ValueError("Could not find array in TypeScript file")
    
    array_content = content[start:end]
    
    # Clean up the content for JSON parsing
    # Remove TypeScript-specific syntax
    array_content = array_content.replace('undefined', 'null')
    array_content = array_content.replace('true', 'true')
    array_content = array_content.replace('false', 'false')
    
    # Handle trailing commas in arrays
    array_content = re.sub(r',\s*]', ']', array_content)
    array_content = re.sub(r',\s*}', '}', array_content)
    
    # Parse the data
    data = json.loads(array_content)
    return data

def save_fuzzing_data(data: List[Dict]) -> None:
    """Save fuzzing data back to TypeScript file"""
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        original_content = f.read()
    
    # Convert data to TypeScript format
    ts_array = json.dumps(data, indent=2, ensure_ascii=False)
    
    # Replace the array in the original content
    start = original_content.find('[')
    end = original_content.rfind(']') + 1
    if start == -1 or end == 0:
        raise ValueError("Could not find array in TypeScript file")
    
    new_content = original_content[:start] + ts_array + original_content[end:]
    
    with open('data/fuzzingData.ts', 'w', encoding='utf-8') as f:
        f.write(new_content)

def standardize_tags() -> None:
    """Main function to standardize all tags"""
    print("Loading fuzzing data...")
    data = load_fuzzing_data()
    
    # Define standardization mappings
    category_mapping = {
        # Standardize category tags
        'mutation-based': 'Mutation-based',
        'coverage-guided': 'Coverage-guided',
        'symbolic-execution': 'Symbolic Execution',
        'hybrid': 'Hybrid',
        'generation-based': 'Generation-based',
        'grammar-based': 'Grammar-based',
        'in-process': 'In-process',
        'directed-box': 'Directed Fuzzing',
        'kernel': 'Kernel Fuzzing',
        'whitebox': 'White-box',
        'blackbox': 'Black-box',
        'greybox': 'Grey-box',
        ' evolutionary': 'Evolutionary',
    }
    
    domain_mapping = {
        # Standardize domain tags
        'binary-analysis': 'Binary Analysis',
        'binary': 'Binary Analysis',
        'kernel': 'Kernel',
        'operating systems': 'Operating Systems',
        'web': 'Web',
        'iot': 'IoT',
        'driver': 'Driver',
        'network': 'Network',
        'mobile': 'Mobile',
        'embedded': 'Embedded',
        'database': 'Database',
        'api': 'API',
        'system': 'System',
        'application': 'Application',
        'protocol': 'Protocol',
        'firmware': 'Firmware',
        'automotive': 'Automotive',
        'blockchain': 'Blockchain',
        'machine learning': 'Machine Learning',
        'ai': 'AI',
    }
    
    technique_mapping = {
        # Standardize technique tags
        'instrumentation': 'Instrumentation',
        'edge coverage': 'Edge Coverage',
        'multi-modal': 'Multi-modal',
        'sanitizers': 'Sanitizers',
        'system call generation': 'System Call Generation',
        'kernel testing': 'Kernel Testing',
        'symbolic-execution': 'Symbolic Execution',
        'constraint solving': 'Constraint Solving',
        'grammar-based': 'Grammar-based',
        'mutation-based': 'Mutation-based',
        'llm-based': 'LLM-based',
        'coverage-guided': 'Coverage-guided',
        'genetic algorithm': 'Genetic Algorithm',
        'neural network': 'Neural Network',
        'machine learning': 'Machine Learning',
        'static analysis': 'Static Analysis',
        'dynamic analysis': 'Dynamic Analysis',
        'taint analysis': 'Taint Analysis',
        'concolic execution': 'Concolic Execution',
        'feedback-driven': 'Feedback-driven',
        'evolutionary': 'Evolutionary',
        'hybrid': 'Hybrid',
    }
    
    language_mapping = {
        # Standardize language tags
        'c': 'C',
        'c++': 'C++',
        'python': 'Python',
        'java': 'Java',
        'javascript': 'JavaScript',
        'typescript': 'TypeScript',
        'go': 'Go',
        'rust': 'Rust',
        'swift': 'Swift',
        'kotlin': 'Kotlin',
        'ruby': 'Ruby',
        'php': 'PHP',
        'c#': 'C#',
        'f#': 'F#',
        'objective-c': 'Objective-C',
        'shell': 'Shell',
        'bash': 'Bash',
        'perl': 'Perl',
        'lua': 'Lua',
        'r': 'R',
        'matlab': 'MATLAB',
        'julia': 'Julia',
    }
    
    print("Standardizing tags...")
    
    # Track changes
    changes = defaultdict(int)
    
    for item in data:
        # Standardize category
        old_category = item.get('category', [])
        new_category = []
        for tag in old_category:
            standardized = category_mapping.get(tag.lower(), tag.title())
            if standardized != tag:
                changes['category'] += 1
            new_category.append(standardized)
        item['category'] = new_category
        
        # Standardize domain
        old_domain = item.get('domain', [])
        new_domain = []
        for tag in old_domain:
            standardized = domain_mapping.get(tag.lower(), tag.title())
            if standardized != tag:
                changes['domain'] += 1
            new_domain.append(standardized)
        item['domain'] = new_domain
        
        # Standardize technique
        old_technique = item.get('technique', [])
        new_technique = []
        for tag in old_technique:
            standardized = technique_mapping.get(tag.lower(), tag.title())
            if standardized != tag:
                changes['technique'] += 1
            new_technique.append(standardized)
        item['technique'] = new_technique
        
        # Standardize language
        old_language = item.get('language', [])
        new_language = []
        for tag in old_language:
            standardized = language_mapping.get(tag.lower(), tag.title())
            if standardized != tag:
                changes['language'] += 1
            new_language.append(standardized)
        item['language'] = new_language
    
    print(f"Tag standardization complete. Changes made:")
    for field, count in changes.items():
        print(f"  {field}: {count} changes")
    
    # Save the updated data
    print("Saving updated data...")
    save_fuzzing_data(data)
    print("Data saved successfully!")

def analyze_tags() -> None:
    """Analyze current tag distribution"""
    print("Analyzing current tag distribution...")
    data = load_fuzzing_data()
    
    # Collect all tags
    categories = defaultdict(int)
    domains = defaultdict(int)
    techniques = defaultdict(int)
    languages = defaultdict(int)
    
    for item in data:
        for tag in item.get('category', []):
            categories[tag] += 1
        for tag in item.get('domain', []):
            domains[tag] += 1
        for tag in item.get('technique', []):
            techniques[tag] += 1
        for tag in item.get('language', []):
            languages[tag] += 1
    
    print(f"\n=== Tag Distribution Analysis ===")
    print(f"Total items: {len(data)}")
    
    print(f"\n=== Categories ({len(categories)} unique) ===")
    for tag, count in sorted(categories.items(), key=lambda x: x[1], reverse=True)[:20]:
        print(f"  {tag}: {count}")
    
    print(f"\n=== Domains ({len(domains)} unique) ===")
    for tag, count in sorted(domains.items(), key=lambda x: x[1], reverse=True)[:15]:
        print(f"  {tag}: {count}")
    
    print(f"\n=== Techniques ({len(techniques)} unique) ===")
    for tag, count in sorted(techniques.items(), key=lambda x: x[1], reverse=True)[:15]:
        print(f"  {tag}: {count}")
    
    print(f"\n=== Languages ({len(languages)} unique) ===")
    for tag, count in sorted(languages.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  {tag}: {count}")

if __name__ == "__main__":
    analyze_tags()
    print("\n" + "="*50)
    standardize_tags()
    print("\n" + "="*50)
    analyze_tags()