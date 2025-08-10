# Fuzzing Survey Website

基于 **Next.js + Node.js + Vercel** 技术栈构建的在线 Fuzz（模糊测试）技术调研平台。  
本网站旨在收录并整理高质量的 **Fuzzing 相关论文与开源工具**，为研究人员、开发者和安全爱好者提供一站式参考。

## 🎯 项目目标
- **论文收录**：选取 CCF B 类及以上会议/期刊的模糊测试相关论文，提供出处、摘要、标签等信息。
- **工具收录**：选择开源且广泛使用的 Fuzzing 工具，附带 GitHub 链接、技术特点、适用场景等。
- **标签体系**：为论文和工具打上多维标签（出处、分类、技术、适用领域等），方便快速检索。
- **可视化统计**：按时间、技术类别、会议分布等进行可视化分析。
- **全栈实现**：前端使用 Next.js 构建，后端 API 与数据存储由 Node.js 实现，部署在 Vercel。

---

## 📚 数据收录标准

### 论文标准
- 来源于 **CCF B 类及以上** 会议或期刊（如 IEEE S&P, USENIX Security, CCS, NDSS, ICSE, ASE, TOSEM 等）。
- 与 Fuzzing 技术密切相关（覆盖算法、架构、性能优化、应用场景等）。
- 提供完整的出处（会议/期刊名称、年份、DOI/链接）。

### 工具标准
- 开源且在安全社区或工业界具有一定影响力（GitHub star ≥ 500 或有广泛使用案例）。
- 明确提供安装与使用说明。
- 技术特色明显（如 AFL 系列、LibFuzzer、Honggfuzz、ClusterFuzz、OSS-Fuzz 等）。

---

## 🏷 标签体系

### 通用标签
- **来源**（Source）：如 `IEEE S&P 2024`、`USENIX Security 2023`
- **类型**（Type）：`Paper` / `Tool`
- **分类**（Category）：`Mutation-based` / `Generation-based` / `Hybrid` / `Symbolic Execution`
- **应用领域**（Domain）：`Binary Analysis` / `Kernel` / `IoT` / `Web`
- **核心技术**（Technique）：`Coverage-guided` / `Grammar-based` / `Machine Learning`
- **实现语言**（Language）：`C` / `C++` / `Rust` / `Python`
- **开源状态**（Open Source）：`Yes` / `No`

---

## 🛠 技术栈

- **前端**：Next.js 14（App Router）+ TypeScript + Tailwind CSS
- **后端**：Next.js API Routes（Node.js 运行环境）
- **数据库**：初期可使用 JSON/Markdown 数据文件，后期可接入 PostgreSQL / Supabase
- **部署平台**：Vercel（自动构建、Serverless API、CDN 加速）
- **可视化**：Chart.js / ECharts

---

## 📂 数据结构示例

```json
[
  {
    "id": "afl-2015",
    "name": "American Fuzzy Lop (AFL)",
    "type": "Tool",
    "source": "GitHub",
    "year": 2015,
    "link": "https://github.com/google/AFL",
    "category": ["Mutation-based", "Coverage-guided"],
    "domain": ["Binary Analysis"],
    "technique": ["Instrumentation", "Edge Coverage"],
    "language": ["C"],
    "openSource": true,
    "description": "A popular mutation-based fuzzer using compile-time instrumentation and genetic algorithms."
  },
  {
    "id": "honggfuzz-2019",
    "name": "Honggfuzz",
    "type": "Tool",
    "source": "GitHub",
    "year": 2019,
    "link": "https://github.com/google/honggfuzz",
    "category": ["Mutation-based", "Hybrid"],
    "domain": ["Binary Analysis", "Kernel"],
    "technique": ["Coverage-guided", "Sanitizers"],
    "language": ["C"],
    "openSource": true,
    "description": "Security-oriented, feedback-driven, evolutionary fuzzer with a powerful feature set."
  },
  {
    "id": "angora-icse-2018",
    "name": "Angora: Efficient Fuzzing by Principled Search",
    "type": "Paper",
    "source": "ICSE 2018",
    "year": 2018,
    "doi": "10.1145/3180155.3180225",
    "link": "https://web.cs.ucdavis.edu/~hchen/paper/angora.pdf",
    "category": ["Mutation-based", "Coverage-guided"],
    "domain": ["Binary Analysis"],
    "technique": ["Gradient Descent", "Search-based"],
    "language": ["C++"],
    "openSource": false,
    "description": "Angora introduces a search-based mutation strategy guided by gradient descent."
  }
]
