# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Common Commands

### Development
```bash
# Start development server (runs on localhost:3000 by default)
npm run dev

# Build the application for production
npm run build

# Start production server locally
npm run start

# Run linting
npm run lint
```

### Data Processing
The fuzzing data is sourced from the `FuzzingPaper/README.md` file and contains 1130 papers from top-tier conferences. To process or update the data:

```bash
# The data processing scripts were used during initial setup
# fuzzingData.ts contains the complete dataset with 6 tools + 1130 papers
# Backup is available in fuzzingData_backup.ts

# Verify data integrity with grep commands
echo "工具数量: $(grep -c 'type: "Tool"' data/fuzzingData.ts)"
echo "论文数量: $(grep -c 'type: "Paper"' data/fuzzingData.ts)"
```

### Data Quality and Tag Enhancement
```bash
# Analyze current tag distribution and quality
python analyze_current_tags.py

# AI-powered tag enhancement (requires Ollama)
python sample_label.py --abstract "论文摘要文本"                    # Single abstract
python sample_label.py --file abstracts.txt --output tags.json     # Batch processing

# Update project data with AI-enhanced tags (核心功能)
python update_paper_tags.py --limit 5 --papers-only               # Test with 5 papers
python update_paper_tags.py --start-index 100 --limit 50          # Process papers 100-149
python update_paper_tags.py --papers-only --output data/fuzzingData_enhanced.ts  # Full enhancement

# Traditional tag processing scripts
python enhance_paper_tags.py
python smart_tag_enhancer.py
python fix_tag_standardization.py
python verify_fix.py
python test_filter_accuracy.py
```

## Architecture Overview

This is a Next.js 14 application using the App Router architecture, built as a comprehensive survey platform for fuzzing research papers and tools.

### Core Data Structure
All data follows the `FuzzingItem` interface defined in `types/index.ts`:
- `id`: Unique identifier (e.g., "afl-2015", "angora-icse-2018")
- `type`: "Paper" | "Tool"
- `category`: Array of fuzzing categories (Mutation-based, Coverage-guided, etc.)
- `domain`: Array of application domains (Binary Analysis, Web, Kernel, etc.)
- `technique`: Array of techniques (Instrumentation, Neural Networks, etc.)
- `language`: Array of implementation languages
- `source`: Conference/journal name or GitHub
- `year`: Publication year
- `openSource`: Boolean flag

### Component Architecture

#### Navigation and Layout
- `components/Navigation.tsx`: Main navigation with active state highlighting
- `app/layout.tsx`: Root layout with global styles and navigation

#### Page Structure
- `app/page.tsx`: Homepage with overview and category exploration
- `app/papers/page.tsx`: Papers listing with advanced filtering
- `app/tools/page.tsx`: Tools listing with filtering
- `app/statistics/page.tsx`: Data visualization and statistics

#### Filtering System (Key Feature)
The application implements a sophisticated tag-based filtering system:

**SearchBar Component** (`components/SearchBar.tsx`):
- Handles text search across multiple fields (name, description, category, domain, technique)
- Integrates with tag filters for combined search+filter functionality
- Uses `applyFilters()` function to process FilterOptions

**TagSelector Component** (`components/TagSelector.tsx`):
- Renders a button to open the tag selection modal
- Manages filter state and displays selected tags as removable pills
- Handles tag removal with individual "×" buttons

**TagModal Component** (`components/TagModal.tsx`):
- Full-screen modal with 7 filtering dimensions
- Dynamically extracts all available tags from the current dataset
- Implements toggle functionality for tag selection
- Provides "Clear All Filters" and "Apply Filter" actions

**Filter Options Structure**:
```typescript
interface FilterOptions {
  types: ("Paper" | "Tool")[];
  categories: string[];
  domains: string[];
  techniques: string[];
  languages: string[];
  years: number[];
  sources: string[];
}
```

### State Management Pattern
Each page (papers, tools) implements its own state management:
- Uses `useState` for filtered data and current filters
- `useCallback` for memoized filter functions
- Filter state is lifted to page level for optimal performance
- TagSelector receives `onFiltersChange` callback to update page state

### Data Flow
1. **Initial Load**: `fuzzingData` imported from `data/fuzzingData.ts`
2. **Page Filtering**: Pages filter data by `type` (Paper/Tool) on mount
3. **User Interaction**: Tag selection triggers filter updates via callbacks
4. **Search Integration**: Text search is applied on top of tag filters
5. **UI Updates**: Filtered results trigger re-renders with updated counts

### Styling and UI
- **Tailwind CSS**: Primary styling framework
- **Responsive Design**: Mobile-first approach with breakpoints
- **Component Modularity**: Reusable UI components
- **State-Driven UI**: Conditional rendering based on filter states

### Data Characteristics
- **Scale**: 1136 total items (6 tools + 1130 papers)
- **Time Range**: 2008-2025 (18 years of research)
- **Quality**: 71% from CCF A-class conferences (USENIX Security, CCS, S&P, NDSS, ICSE, ASE)
- **Top Conferences**: USENIX Security (546 papers), ICSE (68), CCS (63), ISSTA (54)
- **Coverage**: 34 different conferences/journals represented

### AI-Powered Tag Enhancement System
The repository implements a comprehensive AI-driven tag enhancement pipeline to improve the accuracy and completeness of paper metadata:

**Core Scripts:**
- `sample_label.py`: AI-powered tag extraction from paper abstracts using Ollama
- `update_paper_tags.py`: Intelligent data enhancement that integrates AI-extracted tags into the project's TypeScript data structure

**AI Enhancement Process:**
1. **Abstract Extraction**: Automatically extracts or creates abstracts from existing paper data
2. **AI Analysis**: Uses Ollama models to analyze abstracts and extract relevant tags
3. **Intelligent Mapping**: Maps AI-extracted tags to existing data fields (category, domain, technique, language)
4. **Automatic Updates**: Safely updates the `fuzzingData.ts` file while preserving data integrity

**Tag Classification System:**
- **Category**: Fuzzing types (mutation-based, coverage-guided, grammar-based, etc.)
- **Domain**: Application domains (binary-analysis, web, kernel, network, etc.)
- **Technique**: Technical approaches (instrumentation, symbolic-execution, machine-learning, etc.)
- **Language**: Implementation languages (C, C++, Python, Rust, etc.)

**Keyword-Based Mapping:**
The system uses predefined keyword dictionaries to ensure accurate tag categorization and maintain consistency across the dataset.

### Data Processing Pipeline
The repository includes several Python scripts for data quality management:
- `analyze_current_tags.py`: Analyzes current tag distribution and identifies inconsistencies
- `enhance_paper_tags.py`: Enhances paper metadata with additional tags and categories
- `smart_tag_enhancer.py`: AI-powered tag suggestion and standardization
- `fix_tag_standardization.py`: Standardizes tag naming conventions across the dataset
- `verify_fix.py`: Validates data integrity after processing operations
- `test_filter_accuracy.py`: Tests filtering system accuracy and performance

### Key Implementation Details
- **Path Aliases**: `@/*` maps to project root (configured in `tsconfig.json`)
- **Type Safety**: Full TypeScript implementation with strict mode
- **Performance**: Client-side filtering with memoization for large datasets
- **Modal System**: Fixed overlay with backdrop click handling
- **Dynamic Tag Extraction**: UI automatically discovers available tags from current data
- **Data Processing**: Automated scripts ensure data quality and tag consistency
- **AI Integration**: Ollama-based AI system for intelligent tag extraction and enhancement
- **Data Integrity**: Automatic backup creation and safe parsing mechanisms for large datasets
- **Incremental Processing**: Support for batch processing with resume capabilities for large-scale operations

### External Dependencies
- **Ollama**: Required for AI-powered tag enhancement (default model: gemma3n:e2b)
- **Python 3.x**: Required for data processing and AI enhancement scripts
- **Node.js**: Required for Next.js application runtime

The architecture prioritizes user experience with fast filtering, intuitive tag selection, and comprehensive coverage of the fuzzing research landscape, augmented by AI-driven data quality improvements.