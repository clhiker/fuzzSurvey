import json
import re
import argparse
from typing import List, Dict, Any
from sample_label import FuzzingPaperTagger

def parse_fuzzing_data(file_path: str) -> List[Dict[str, Any]]:
    """
    Parse the fuzzingData.ts file and extract paper information.
    
    Args:
        file_path: Path to the fuzzingData.ts file
        
    Returns:
        List of paper dictionaries
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Extract the fuzzingData array using regex
    pattern = r'export const fuzzingData: FuzzingItem\[\] = (\[.*?\]);'
    match = re.search(pattern, content, re.DOTALL)
    
    if not match:
        raise ValueError("Could not find fuzzingData array in the file")
    
    # Parse the JSON-like array using a more reliable approach
    data_str = match.group(1)
    
    # Convert TypeScript to Python-compatible format
    data_str = data_str.replace('true', 'True').replace('false', 'False')
    
    try:
        # Try to use eval for parsing (since ast.literal_eval is too strict)
        data = eval(data_str)
    except Exception as e:
        print(f"Warning: Manual parsing required due to: {e}")
        # More robust manual parsing
        data = []
        
        # Split by closing bracket followed by comma and opening bracket
        items = []
        current_item = ""
        brace_level = 0
        in_string = False
        
        for char in data_str:
            if char == '"' and (not current_item.endswith('\\') or current_item.endswith('\\\\')):
                in_string = not in_string
            elif not in_string:
                if char == '{':
                    if brace_level == 0:
                        current_item = ""
                    brace_level += 1
                elif char == '}':
                    brace_level -= 1
                    if brace_level == 0:
                        items.append(current_item + '}')
                        continue
            
            if brace_level > 0 or in_string:
                current_item += char
        
        for item_str in items:
            if not item_str.strip():
                continue
                
            paper = {}
            lines = item_str.strip('{}').split('\n')
            for line in lines:
                line = line.strip()
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) == 2:
                        key = parts[0].strip()
                        value = parts[1].strip().rstrip(',')
                        
                        # Clean up key
                        if key.startswith('"') and key.endswith('"'):
                            key = key[1:-1]
                        
                        if key == 'id' or key == 'name' or key == 'type' or key == 'source' or key == 'link' or key == 'description':
                            # Handle string values with quotes
                            if value.startswith('"') and value.endswith('"'):
                                value = value[1:-1]
                            # Handle escaped quotes
                            value = value.replace('\\"', '"').replace('\\\\', '\\')
                            paper[key] = value
                        elif key == 'year':
                            paper[key] = int(value)
                        elif key == 'openSource':
                            paper[key] = value == 'true'
                        elif key in ['category', 'domain', 'technique', 'language']:
                            # Parse array values
                            if value.startswith('[') and value.endswith(']'):
                                array_content = value[1:-1].strip()
                                if array_content:
                                    # Split by commas but respect quoted strings
                                    array_items = []
                                    current_item = ""
                                    in_array_string = False
                                    
                                    for char in array_content:
                                        if char == '"' and (not current_item.endswith('\\') or current_item.endswith('\\\\')):
                                            in_array_string = not in_array_string
                                        
                                        if char == ',' and not in_array_string:
                                            if current_item.strip():
                                                array_items.append(current_item.strip())
                                            current_item = ""
                                        else:
                                            current_item += char
                                    
                                    if current_item.strip():
                                        array_items.append(current_item.strip())
                                    
                                    paper[key] = [item.strip().strip('"') for item in array_items if item.strip()]
                                else:
                                    paper[key] = []
                            else:
                                paper[key] = []
            
            if paper:
                data.append(paper)
    
    return data

def extract_paper_abstract(paper: Dict[str, Any]) -> str:
    """
    Extract or create an abstract from paper data.
    
    Args:
        paper: Paper dictionary
        
    Returns:
        Abstract string
    """
    # Try to get abstract from description or create one from available info
    description = paper.get('description', '')
    name = paper.get('name', '')
    source = paper.get('source', '')
    year = paper.get('year', '')
    
    if description and description != f"Paper from {source} {year}: {name}":
        # Use the description as abstract if it's not the default template
        return description
    else:
        # Create a basic abstract from available information
        return f"This paper presents {name}, published in {source} {year}. " \
               f"It focuses on fuzzing research in the domain of {', '.join(paper.get('domain', []))}."

def enhance_paper_tags(paper: Dict[str, Any], tagger: FuzzingPaperTagger) -> Dict[str, Any]:
    """
    Enhance paper tags using AI-based extraction.
    
    Args:
        paper: Original paper dictionary
        tagger: FuzzingPaperTagger instance
        
    Returns:
        Enhanced paper dictionary
    """
    # Extract abstract
    abstract = extract_paper_abstract(paper)
    
    # Extract tags using AI
    result = tagger.extract_tags(abstract, max_tags=10)
    
    if result.get('success', False):
        enhanced_tags = result['tags']
        primary_category = result.get('primary_category', '')
        
        # Create a copy of the original paper
        enhanced_paper = paper.copy()
        
        # Categorize extracted tags into appropriate fields
        new_categories = set(paper.get('category', []))
        new_domains = set(paper.get('domain', []))
        new_techniques = set(paper.get('technique', []))
        new_languages = set(paper.get('language', []))
        
        # Category mapping
        category_keywords = {
            'mutation-based': ['mutation', 'mutation-based'],
            'coverage-guided': ['coverage', 'coverage-guided'],
            'grammar-based': ['grammar', 'grammar-based'],
            'evolutionary': ['evolutionary', 'genetic'],
            'hybrid': ['hybrid'],
            'symbolic': ['symbolic', 'symbolic execution'],
            'greybox': ['greybox', 'grey-box'],
            'whitebox': ['whitebox', 'white-box'],
            'blackbox': ['blackbox', 'black-box']
        }
        
        # Domain mapping
        domain_keywords = {
            'binary-analysis': ['binary', 'binary analysis'],
            'web': ['web', 'web security'],
            'kernel': ['kernel', 'kernel security'],
            'network': ['network', 'network protocols'],
            'iot': ['iot', 'embedded'],
            'mobile': ['mobile', 'android', 'ios'],
            'database': ['database'],
            'file-system': ['file system', 'filesystem']
        }
        
        # Technique mapping
        technique_keywords = {
            'instrumentation': ['instrumentation', 'compile-time'],
            'symbolic-execution': ['symbolic execution', 'symbolic'],
            'machine-learning': ['machine learning', 'ml', 'neural network'],
            'constraint-solving': ['constraint solving', 'constraint'],
            'sanitizers': ['sanitizers'],
            'taint-analysis': ['taint analysis', 'taint'],
            'gradient-descent': ['gradient descent']
        }
        
        # Language mapping
        language_keywords = {
            'C': ['c'],
            'C++': ['c++', 'cpp'],
            'Python': ['python'],
            'Java': ['java'],
            'Rust': ['rust'],
            'Go': ['go'],
            'JavaScript': ['javascript', 'js']
        }
        
        # Process extracted tags
        for tag in enhanced_tags:
            tag_lower = tag.lower()
            assigned = False
            
            # Check categories
            for cat, keywords in category_keywords.items():
                if any(keyword in tag_lower for keyword in keywords):
                    new_categories.add(cat)
                    assigned = True
                    break
            
            # Check domains
            if not assigned:
                for dom, keywords in domain_keywords.items():
                    if any(keyword in tag_lower for keyword in keywords):
                        new_domains.add(dom)
                        assigned = True
                        break
            
            # Check techniques
            if not assigned:
                for tech, keywords in technique_keywords.items():
                    if any(keyword in tag_lower for keyword in keywords):
                        new_techniques.add(tech)
                        assigned = True
                        break
            
            # Check languages
            if not assigned:
                for lang, keywords in language_keywords.items():
                    if any(keyword in tag_lower for keyword in keywords):
                        new_languages.add(lang)
                        assigned = True
                        break
            
            # If not assigned to any category, add as a technique
            if not assigned:
                new_techniques.add(tag)
        
        # Update paper with enhanced tags
        original_categories = paper.get('category', [])
        original_domains = paper.get('domain', [])
        original_techniques = paper.get('technique', [])
        original_languages = paper.get('language', [])
        
        enhanced_paper['category'] = list(new_categories)
        enhanced_paper['domain'] = list(new_domains)
        enhanced_paper['technique'] = list(new_techniques)
        enhanced_paper['language'] = list(new_languages)
        
        # Only mark as enhanced if there were actual changes
        had_changes = (list(new_categories) != original_categories or
                      list(new_domains) != original_domains or
                      list(new_techniques) != original_techniques or
                      list(new_languages) != original_languages)
        
        # Add metadata about the enhancement
        enhanced_paper['_enhanced'] = had_changes
        enhanced_paper['_ai_summary'] = result.get('summary', '')
        enhanced_paper['_ai_primary_category'] = primary_category
        enhanced_paper['_ai_tags'] = enhanced_tags
        
        return enhanced_paper
    else:
        # Return original paper if AI enhancement failed
        print(f"Warning: AI enhancement failed for paper {paper.get('id', 'unknown')}")
        return paper

def generate_typescript_file(data: List[Dict[str, Any]], output_file: str):
    """
    Generate the updated fuzzingData.ts file.
    
    Args:
        data: Enhanced paper data
        output_file: Output file path
    """
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('import { FuzzingItem } from "@/types";\n\n')
        f.write('export const fuzzingData: FuzzingItem[] = [\n')
        
        for i, item in enumerate(data):
            # Convert Python types to TypeScript syntax
            item_str = '  {\n'
            
            # Required fields
            item_str += f'    id: "{item["id"]}",\n'
            item_str += f'    name: "{item["name"]}",\n'
            item_str += f'    type: "{item["type"]}",\n'
            item_str += f'    source: "{item["source"]}",\n'
            item_str += f'    year: {item["year"]},\n'
            item_str += f'    link: "{item["link"]}",\n'
            
            # Array fields
            item_str += f'    category: {json.dumps(item.get("category", []))},\n'
            item_str += f'    domain: {json.dumps(item.get("domain", []))},\n'
            item_str += f'    technique: {json.dumps(item.get("technique", []))},\n'
            item_str += f'    language: {json.dumps(item.get("language", []))},\n'
            
            # Boolean field
            item_str += f'    openSource: {str(item["openSource"]).lower()},\n'
            
            # Description
            item_str += f'    description: "{item["description"]}",\n'
            
            # Optional DOI
            if 'doi' in item and item['doi']:
                item_str += f'    doi: "{item["doi"]}",\n'
            
            # Remove enhancement metadata for the final output
            if '_enhanced' in item:
                item.pop('_enhanced')
            if '_ai_summary' in item:
                item.pop('_ai_summary')
            if '_ai_primary_category' in item:
                item.pop('_ai_primary_category')
            if '_ai_tags' in item:
                item.pop('_ai_tags')
            
            item_str += '  }'
            
            if i < len(data) - 1:
                item_str += ',\n'
            else:
                item_str += '\n'
            
            f.write(item_str)
        
        f.write('];\n')

def main():
    parser = argparse.ArgumentParser(description="Enhance paper tags in fuzzingData.ts using AI")
    parser.add_argument("--input", type=str, default="data/fuzzingData.ts", help="Input fuzzingData.ts file")
    parser.add_argument("--output", type=str, default="data/fuzzingData_enhanced.ts", help="Output file path")
    parser.add_argument("--limit", type=int, help="Limit processing to N papers (for testing)")
    parser.add_argument("--start-index", type=int, default=0, help="Start processing from this index")
    parser.add_argument("--model", type=str, default="gemma3n:e2b", help="Ollama model to use")
    parser.add_argument("--papers-only", action="store_true", help="Only process papers, skip tools")
    
    args = parser.parse_args()
    
    # Create tagger instance
    tagger = FuzzingPaperTagger(model=args.model)
    
    # Parse input data
    print(f"Loading data from {args.input}...")
    data = parse_fuzzing_data(args.input)
    
    # Filter papers if requested
    if args.papers_only:
        original_data = [item for item in data if item.get('type') == 'Paper']
    else:
        original_data = data
    
    print(f"Found {len(original_data)} items to process")
    
    # Apply limits
    if args.start_index > 0:
        original_data = original_data[args.start_index:]
        print(f"Starting from index {args.start_index}")
    
    if args.limit and args.limit > 0:
        original_data = original_data[:args.limit]
        print(f"Limited to {args.limit} items")
    
    # Process papers
    enhanced_data = []
    for i, item in enumerate(original_data):
        print(f"[{i+1}/{len(original_data)}] Processing: {item['name']}")
        
        if item.get('type') == 'Paper':
            enhanced_item = enhance_paper_tags(item, tagger)
        else:
            # Keep tools unchanged
            enhanced_item = item
        
        enhanced_data.append(enhanced_item)
    
    # If we filtered, merge with original data
    if args.papers_only or args.start_index > 0 or args.limit:
        final_data = data.copy()
        
        # Find the papers we processed and replace them
        for i, enhanced_item in enumerate(enhanced_data):
            original_index = args.start_index + i if args.start_index > 0 else i
            if original_index < len(final_data):
                final_data[original_index] = enhanced_item
    else:
        final_data = enhanced_data
    
    # Count enhanced papers before generating output file
    enhanced_count = len([item for item in final_data if item.get('_enhanced', False)])
    
    # Generate output file
    print(f"Generating enhanced data file: {args.output}")
    generate_typescript_file(final_data, args.output)
    
    print(f"Final data count: {len(final_data)}")
    print(f"Enhanced papers: {enhanced_count}")
    print(f"Successfully processed {enhanced_count} papers")
    print(f"Output saved to {args.output}")

if __name__ == "__main__":
    main()