import json
import argparse
from typing import List, Dict, Optional
from ollama import chat
from ollama import ChatResponse
import csv
import os

class FuzzingPaperTagger:
    def __init__(self, model: str = 'gemma3n:e2b'):
        self.model = model
        self.system_prompt = """You are an expert in fuzz testing and software security research with deep knowledge of:
- Fuzzing techniques (mutation-based, coverage-guided, grammar-based, etc.)
- Application domains (binary analysis, web security, kernel security, etc.)
- Implementation approaches and technologies
- Research methodologies and evaluation strategies

When analyzing paper abstracts, extract relevant tags that capture the essence of the research paper's contributions, techniques, and domain focus."""

    def extract_tags(self, abstract: str, max_tags: int = 8) -> Dict:
        """
        Extract comprehensive tags from a fuzzing paper abstract.
        
        Args:
            abstract: The paper abstract text
            max_tags: Maximum number of tags to extract
            
        Returns:
            Dictionary containing tags and metadata
        """
        enhanced_prompt = f"""Please analyze the following fuzzing research paper abstract and extract a comprehensive set of tags. Consider these dimensions:

1. **Fuzzing Category**: What type of fuzzing approach? (e.g., Mutation-based, Coverage-guided, Grammar-based, Evolutionary, Hybrid, etc.)
2. **Application Domain**: What domain is being tested? (e.g., Binary Analysis, Web Security, Kernel Security, Network Protocols, IoT, etc.)
3. **Techniques**: What specific techniques are used? (e.g., Instrumentation, Symbolic Execution, Machine Learning, Neural Networks, etc.)
4. **Implementation**: What languages or technologies? (e.g., C/C++, Python, LLVM, etc.)
5. **Research Focus**: What is the main contribution? (e.g., Performance Optimization, Vulnerability Discovery, Tool Development, etc.)

Abstract content:
{abstract}

Please provide:
1. A list of {max_tags} or fewer key tags, separated by commas
2. A brief summary (1-2 sentences) of the paper's main contribution
3. The primary fuzzing category identified

Format your response as JSON with these keys:
- "tags": [comma-separated list of tags]
- "summary": "brief summary"
- "primary_category": "main category"
"""

        try:
            response: ChatResponse = chat(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": enhanced_prompt}
                ]
            )
            
            # Clean the response by removing markdown code blocks if present
            response_content = response.message.content.strip()
            if response_content.startswith('```json'):
                response_content = response_content[7:]  # Remove ```json
            if response_content.startswith('```'):
                response_content = response_content[3:]  # Remove ```
            if response_content.endswith('```'):
                response_content = response_content[:-3]  # Remove closing ```
            
            response_content = response_content.strip()
            
            # Parse the response as JSON
            result = json.loads(response_content)
            # Handle tags properly - if it's a list, use it directly; if it's a string, split by commas
            tags = result.get("tags", [])
            if isinstance(tags, str):
                tags = [tag.strip() for tag in tags.split(",")]
            elif not isinstance(tags, list):
                tags = []
            
            return {
                "success": True,
                "tags": tags,
                "summary": result.get("summary", ""),
                "primary_category": result.get("primary_category", ""),
                "raw_response": response.message.content
            }
            
        except json.JSONDecodeError:
            # Fallback to simple parsing if JSON fails
            return {
                "success": False,
                "tags": response.message.content.split(",")[:max_tags],
                "summary": "",
                "primary_category": "",
                "raw_response": response.message.content
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "tags": [],
                "summary": "",
                "primary_category": ""
            }

    def process_batch(self, abstracts: List[str]) -> List[Dict]:
        """
        Process multiple abstracts in batch.
        
        Args:
            abstracts: List of paper abstracts
            
        Returns:
            List of tagging results for each abstract
        """
        results = []
        for i, abstract in enumerate(abstracts):
            print(f"Processing abstract {i+1}/{len(abstracts)}...")
            result = self.extract_tags(abstract)
            result["abstract_index"] = i
            results.append(result)
        return results

    def save_results(self, results: List[Dict], output_file: str, format: str = "json"):
        """
        Save tagging results to file.
        
        Args:
            results: List of tagging results
            output_file: Output file path
            format: Output format ("json" or "csv")
        """
        if format == "json":
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
        elif format == "csv":
            with open(output_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["Index", "Success", "Tags", "Summary", "Primary Category", "Error"])
                for result in results:
                    writer.writerow([
                        result.get("abstract_index", ""),
                        result.get("success", False),
                        ",".join(result.get("tags", [])),
                        result.get("summary", ""),
                        result.get("primary_category", ""),
                        result.get("error", "")
                    ])

def main():
    parser = argparse.ArgumentParser(description="Extract tags from fuzzing paper abstracts")
    parser.add_argument("--abstract", type=str, help="Single abstract text")
    parser.add_argument("--file", type=str, help="File containing abstracts (one per line)")
    parser.add_argument("--output", type=str, help="Output file path")
    parser.add_argument("--format", choices=["json", "csv"], default="json", help="Output format")
    parser.add_argument("--max-tags", type=int, default=8, help="Maximum number of tags to extract")
    parser.add_argument("--model", type=str, default="gemma3n:e2b", help="Ollama model to use")
    
    args = parser.parse_args()
    
    tagger = FuzzingPaperTagger(model=args.model)
    
    if args.abstract:
        # Process single abstract
        result = tagger.extract_tags(args.abstract, args.max_tags)
        print(f"Tags: {', '.join(result['tags'])}")
        print(f"Summary: {result['summary']}")
        print(f"Primary Category: {result['primary_category']}")
        
        if args.output:
            tagger.save_results([result], args.output, args.format)
            
    elif args.file:
        # Process multiple abstracts from file
        with open(args.file, 'r', encoding='utf-8') as f:
            abstracts = [line.strip() for line in f if line.strip()]
        
        print(f"Found {len(abstracts)} abstracts to process...")
        results = tagger.process_batch(abstracts)
        
        print(f"Processed {len(results)} abstracts")
        success_count = sum(1 for r in results if r.get("success", False))
        print(f"Successfully processed: {success_count}/{len(results)}")
        
        if args.output:
            tagger.save_results(results, args.output, args.format)
        else:
            # Print summary
            for i, result in enumerate(results):
                print(f"\nAbstract {i+1}:")
                print(f"  Tags: {', '.join(result.get('tags', []))}")
                print(f"  Summary: {result.get('summary', '')}")
    else:
        # Use default sample abstract
        sample_abstract = '''
Building Automation Systems (BAS) play a pivotal role in modern smart buildings, integrating sensors, controllers, and software to manage crucial functions such as HVAC, lighting, and more. The global smart building market is on the rise, underscoring the importance of securing BAS networks. This paper introduces the Building Automation System Evaluator (BASE), a specialized fuzzer designed to assess the security of BAS networks. BAS networks typically involve a BAS client communicating with a BAS server through BAS protocols (e.g., BACnet, KNX), each presenting unique challenges in BAS network fuzzing. These challenges encompass complex packet structures and sequencing in BAS protocols, closed-source clients with indeterminable code coverage, and unobservable server status with limited throughput. BASE automatically identifies protocol structures, dynamically instruments clients for code coverage analysis, and monitors responses for new coverage areas. Collected timestamps are used to estimate the input scan intervals of servers, optimizing throughput. We evaluated BASE on various BAS servers and clients, uncovering 13 new vulnerabilities. Furthermore, we present three attack case studies, highlighting the real-world security implications of these vulnerabilities in BAS systems, such as delayed fire detection, loss of climate control, and security breaches. We reported our findings to the respective vendors, who acknowledged the implications, and some have subsequently patched their systems based on our reports.
        '''
        
        print("Processing sample abstract...")
        result = tagger.extract_tags(sample_abstract, args.max_tags)
        
        print(f"\nExtracted Tags: {', '.join(result['tags'])}")
        print(f"Summary: {result['summary']}")
        print(f"Primary Category: {result['primary_category']}")
        
        if result.get('success', False):
            print("\n✓ Processing completed successfully")
        else:
            print("\n⚠ Processing completed with fallback parsing")

if __name__ == "__main__":
    main()