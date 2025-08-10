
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
