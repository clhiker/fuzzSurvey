#\!/usr/bin/env python3
"""
Simple tag standardization script for fuzzing data
Uses regex to directly modify the TypeScript file
"""

import re
from collections import defaultdict

def load_and_analyze_tags():
    """Analyze current tag distribution using regex"""
    print("Analyzing current tag distribution...")
    
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract all tag arrays using regex
    categories = defaultdict(int)
    domains = defaultdict(int)
    techniques = defaultdict(int)
    languages = defaultdict(int)
    
    # Find all category arrays
    category_matches = re.findall(r'category: \[([^\]]*)\]', content)
    for match in category_matches:
        tags = [tag.strip().strip('"\'') for tag in match.split(',') if tag.strip()]
        for tag in tags:
            categories[tag] += 1
    
    # Find all domain arrays
    domain_matches = re.findall(r'domain: \[([^\]]*)\]', content)
    for match in domain_matches:
        tags = [tag.strip().strip('"\'') for tag in match.split(',') if tag.strip()]
        for tag in tags:
            domains[tag] += 1
    
    # Find all technique arrays
    technique_matches = re.findall(r'technique: \[([^\]]*)\]', content)
    for match in technique_matches:
        tags = [tag.strip().strip('"\'') for tag in match.split(',') if tag.strip()]
        for tag in tags:
            techniques[tag] += 1
    
    # Find all language arrays
    language_matches = re.findall(r'language: \[([^\]]*)\]', content)
    for match in language_matches:
        tags = [tag.strip().strip('"\'') for tag in match.split(',') if tag.strip()]
        for tag in tags:
            languages[tag] += 1
    
    print(f"\n=== Tag Distribution Analysis ===")
    
    print(f"\n=== Categories ({len(categories)} unique) ===")
    for tag, count in sorted(categories.items(), key=lambda x: x[1], reverse=True)[:20]:
        print(f"  '{tag}': {count}")
    
    print(f"\n=== Domains ({len(domains)} unique) ===")
    for tag, count in sorted(domains.items(), key=lambda x: x[1], reverse=True)[:15]:
        print(f"  '{tag}': {count}")
    
    print(f"\n=== Techniques ({len(techniques)} unique) ===")
    for tag, count in sorted(techniques.items(), key=lambda x: x[1], reverse=True)[:15]:
        print(f"  '{tag}': {count}")
    
    print(f"\n=== Languages ({len(languages)} unique) ===")
    for tag, count in sorted(languages.items(), key=lambda x: x[1], reverse=True)[:10]:
        print(f"  '{tag}': {count}")
    
    return categories, domains, techniques, languages

def standardize_tags():
    """Standardize tags using regex replacement"""
    print("\nStandardizing tags...")
    
    with open('data/fuzzingData.ts', 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # Define standardization mappings
    category_mapping = {
        'mutation-based': 'Mutation-based',
        'coverage-guided': 'Coverage-guided',
        'symbolic-execution': 'Symbolic Execution',
        'hybrid': 'Hybrid',
        'generation-based': 'Generation-based',
        'grammar-based': 'Grammar-based',
        'in-process': 'In-process',
        'directed-box': 'Directed Fuzzing',
        'kernel': 'Kernel Fuzzing',
    }
    
    domain_mapping = {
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
    }
    
    technique_mapping = {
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
    }
    
    language_mapping = {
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
    }
    
    changes = defaultdict(int)
    
    # Apply standardization for each field
    for old, new in category_mapping.items():
        pattern = rf'category: \[([^\]]*?)"{old}"([^\]]*?)\]'
        replacement = rf'category: [\1"{new}"\2]'
        new_content, count = re.subn(pattern, replacement, content)
        if count > 0:
            changes['category'] += count
            content = new_content
    
    for old, new in domain_mapping.items():
        pattern = rf'domain: \[([^\]]*?)"{old}"([^\]]*?)\]'
        replacement = rf'domain: [\1"{new}"\2]'
        new_content, count = re.subn(pattern, replacement, content)
        if count > 0:
            changes['domain'] += count
            content = new_content
    
    for old, new in technique_mapping.items():
        pattern = rf'technique: \[([^\]]*?)"{old}"([^\]]*?)\]'
        replacement = rf'technique: [\1"{new}"\2]'
        new_content, count = re.subn(pattern, replacement, content)
        if count > 0:
            changes['technique'] += count
            content = new_content
    
    for old, new in language_mapping.items():
        pattern = rf'language: \[([^\]]*?)"{old}"([^\]]*?)\]'
        replacement = rf'language: [\1"{new}"\2]'
        new_content, count = re.subn(pattern, replacement, content)
        if count > 0:
            changes['language'] += count
            content = new_content
    
    print(f"Tag standardization complete. Changes made:")
    for field, count in changes.items():
        print(f"  {field}: {count} changes")
    
    # Save the updated data
    if content \!= original_content:
        print("Saving updated data...")
        with open('data/fuzzingData.ts', 'w', encoding='utf-8') as f:
            f.write(content)
        print("Data saved successfully\!")
        return True
    else:
        print("No changes were made.")
        return False

if __name__ == "__main__":
    load_and_analyze_tags()
    print("\n" + "="*50)
    standardize_tags()
    print("\n" + "="*50)
    load_and_analyze_tags()
EOF < /dev/null
