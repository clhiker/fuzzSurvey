#!/usr/bin/env python3
"""
运行时标签修复脚本
"""

def simple_runtime_fix():
    """创建运行时标签修复"""
    print("创建运行时标签修复...")
    
    # 生成修复后的JavaScript代码
    js_code = '''
// 运行时标签修复功能
function fixTagsRuntime(item) {
    if (item.type !== "Paper") {
        return item;
    }
    
    const text = (item.name + " " + item.description).toLowerCase();
    
    function hasKeywords(words) {
        return words.some(word => text.includes(word));
    }
    
    // 生成新的category标签
    let newCategories = [];
    
    if (hasKeywords(["symbolic", "concolic", "constraint", "smt"])) {
        newCategories.push("symbolic-execution");
    } else if (hasKeywords(["grammar", "syntax", "parsing", "parser"])) {
        newCategories.push("grammar-based");
    } else if (hasKeywords(["machine", "learning", "neural", "ai", "llm", "transformer"])) {
        newCategories.push("machine-learning");
    } else if (hasKeywords(["coverage", "guided", "feedback"])) {
        newCategories.push("coverage-guided");
    } else if (hasKeywords(["directed", "targeted", "goal"])) {
        newCategories.push("directed");
    } else if (hasKeywords(["black", "box"])) {
        newCategories.push("black-box");
    } else if (hasKeywords(["white", "box", "source"])) {
        newCategories.push("white-box");
    } else if (hasKeywords(["gray", "grey", "hybrid"])) {
        newCategories.push("gray-box");
    } else if (hasKeywords(["mutation", "fuzz"])) {
        newCategories.push("mutation-based");
    }
    
    // 生成新的domain标签
    let newDomains = [];
    
    if (hasKeywords(["blockchain", "smart", "contract", "ethereum", "solidity", "bitcoin", "defi"])) {
        newDomains.push("blockchain");
    } else if (hasKeywords(["web", "http", "api", "browser", "javascript"])) {
        newDomains.push("web");
    } else if (hasKeywords(["kernel", "driver", "operating", "system", "os"])) {
        newDomains.push("kernel");
    } else if (hasKeywords(["android", "mobile", "apk"])) {
        newDomains.push("android");
    } else if (hasKeywords(["network", "protocol", "packet", "tcp", "udp"])) {
        newDomains.push("network");
    } else if (hasKeywords(["iot", "embedded", "firmware", "device"])) {
        newDomains.push("iot");
    } else if (hasKeywords(["compiler", "llvm", "gcc", "compilation"])) {
        newDomains.push("compiler");
    } else if (hasKeywords(["database", "sql", "dbms"])) {
        newDomains.push("database");
    } else if (hasKeywords(["hardware", "circuit", "fpga", "asic"])) {
        newDomains.push("hardware");
    } else if (hasKeywords(["crypto", "encryption", "cipher"])) {
        newDomains.push("crypto");
    } else {
        newDomains.push("binary-analysis");
    }
    
    // 生成新的technique标签
    let newTechniques = [];
    
    if (hasKeywords(["llm", "language", "model", "gpt", "transformer"])) {
        newTechniques.push("llm-based");
    } else if (hasKeywords(["machine", "learning", "neural", "ai"])) {
        newTechniques.push("machine-learning");
    } else if (hasKeywords(["symbolic", "concolic", "constraint"])) {
        newTechniques.push("symbolic-execution");
    } else if (hasKeywords(["grammar", "syntax", "parsing"])) {
        newTechniques.push("grammar-based");
    } else if (hasKeywords(["differential", "comparison", "oracle"])) {
        newTechniques.push("differential");
    } else if (hasKeywords(["hybrid", "combined", "multi"])) {
        newTechniques.push("hybrid");
    } else if (hasKeywords(["concolic", "mixed"])) {
        newTechniques.push("concolic");
    } else if (hasKeywords(["instrumentation", "compile", "runtime"])) {
        newTechniques.push("instrumentation");
    } else if (hasKeywords(["sanitizer", "address", "memory"])) {
        newTechniques.push("sanitizers");
    } else if (hasKeywords(["mutation", "bitflip", "arithmetic"])) {
        newTechniques.push("mutation-based");
    }
    
    // 创建修复后的对象
    return {
        ...item,
        category: newCategories.slice(0, 3) || ["mutation-based"],
        domain: newDomains.slice(0, 2) || ["binary-analysis"],
        technique: newTechniques.slice(0, 3) || ["mutation-based"]
    };
}

// 导出修复函数
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { fixTagsRuntime };
} else {
    window.fixTagsRuntime = fixTagsRuntime;
}
'''
    
    with open('data/tagFix.js', 'w', encoding='utf-8') as f:
        f.write(js_code)
    
    print("✅ 运行时标签修复脚本已创建: data/tagFix.js")
    print("\n使用方法:")
    print("1. 在页面中引入这个脚本")
    print("2. 在使用fuzzingData之前，对每条数据应用修复:")
    print("   const fixedData = fuzzingData.map(item => fixTagsRuntime(item));")
    
    # 显示测试结果
    show_test_results()

def show_test_results():
    """显示测试结果"""
    print("\n=== 测试结果示例 ===")
    
    # 模拟测试数据
    test_cases = [
        {
            "name": "Towards Smart Contract Fuzzing",
            "description": "Paper from ICSE 2024: Towards Smart Contract Fuzzing on Ethereum",
            "expected": {
                "categories": ["symbolic-execution"],
                "domains": ["blockchain"],
                "techniques": ["symbolic-execution"]
            }
        },
        {
            "name": "Machine Learning-based Web API Fuzzer",
            "description": "Paper from ASE 2023: Machine Learning-based Web API Fuzzing using Neural Networks",
            "expected": {
                "categories": ["machine-learning"],
                "domains": ["web"],
                "techniques": ["machine-learning"]
            }
        },
        {
            "name": "Grammar-based Protocol Fuzzing",
            "description": "Paper from NDSS 2022: Grammar-based Protocol Fuzzing for Network Security",
            "expected": {
                "categories": ["grammar-based"],
                "domains": ["network"],
                "techniques": ["grammar-based"]
            }
        }
    ]
    
    for i, test in enumerate(test_cases):
        text = (test["name"] + " " + test["description"]).lower()
        
        # 模拟标签逻辑
        def has_keywords(words):
            return any(word in text for word in words)
        
        categories = []
        domains = []
        techniques = []
        
        # 模拟category逻辑
        if has_keywords(["symbolic", "concolic", "constraint", "smt"]):
            categories.append("symbolic-execution")
        elif has_keywords(["grammar", "syntax", "parsing", "parser"]):
            categories.append("grammar-based")
        elif has_keywords(["machine", "learning", "neural", "ai", "llm", "transformer"]):
            categories.append("machine-learning")
        elif has_keywords(["coverage", "guided", "feedback"]):
            categories.append("coverage-guided")
        
        # 模拟domain逻辑
        if has_keywords(["blockchain", "smart", "contract", "ethereum", "solidity", "bitcoin", "defi"]):
            domains.append("blockchain")
        elif has_keywords(["web", "http", "api", "browser", "javascript"]):
            domains.append("web")
        elif has_keywords(["network", "protocol", "packet", "tcp", "udp"]):
            domains.append("network")
        
        # 模拟technique逻辑
        if has_keywords(["symbolic", "concolic", "constraint"]):
            techniques.append("symbolic-execution")
        elif has_keywords(["grammar", "syntax", "parsing"]):
            techniques.append("grammar-based")
        elif has_keywords(["machine", "learning", "neural", "ai"]):
            techniques.append("machine-learning")
        
        print(f"\n测试案例 {i+1}: {test['name']}")
        print(f"  描述: {test['description']}")
        print(f"  预期分类: {test['expected']['categories']}")
        print(f"  实际分类: {categories}")
        print(f"  预期领域: {test['expected']['domains']}")
        print(f"  实际领域: {domains}")
        print(f"  预期技术: {test['expected']['techniques']}")
        print(f"  实际技术: {techniques}")
        
        # 验证结果
        cat_match = set(categories) >= set(test['expected']['categories'])
        dom_match = set(domains) >= set(test['expected']['domains'])
        tech_match = set(techniques) >= set(test['expected']['techniques'])
        
        if cat_match and dom_match and tech_match:
            print(f"  ✅ 测试通过")
        else:
            print(f"  ❌ 测试失败")
            if not cat_match:
                print(f"     分类不匹配")
            if not dom_match:
                print(f"     领域不匹配")
            if not tech_match:
                print(f"     技术不匹配")

if __name__ == "__main__":
    simple_runtime_fix()