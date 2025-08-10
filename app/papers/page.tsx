"use client";

import { useState, useCallback } from "react";
import { FuzzingItem, FilterOptions } from "@/types";
import { fuzzingData } from "@/data/fuzzingData";
import SearchBar from "@/components/SearchBar";
import TagSelector from "@/components/TagSelector";

export default function PapersPage() {
  const allPapers = fuzzingData.filter(item => item.type === "Paper");
  const [papers, setPapers] = useState(allPapers);
  const [currentFilters, setCurrentFilters] = useState<FilterOptions>({
    types: [],
    categories: [],
    domains: [],
    techniques: [],
    languages: [],
    years: [],
    sources: []
  });

  const applyFilters = useCallback((filters: FilterOptions) => {
    setCurrentFilters(filters);
    
    let filtered = allPapers;

    // 应用标签过滤
    if (filters.types.length > 0) {
      filtered = filtered.filter(item => filters.types.includes(item.type));
    }
    
    if (filters.categories.length > 0) {
      filtered = filtered.filter(item => 
        item.category.some(cat => 
          filters.categories.some(filterCat => filterCat.toLowerCase() === cat.toLowerCase())
        )
      );
    }
    
    if (filters.domains.length > 0) {
      filtered = filtered.filter(item => 
        item.domain.some(dom => 
          filters.domains.some(filterDom => filterDom.toLowerCase() === dom.toLowerCase())
        )
      );
    }
    
    if (filters.techniques.length > 0) {
      filtered = filtered.filter(item => 
        item.technique.some(tech => 
          filters.techniques.some(filterTech => filterTech.toLowerCase() === tech.toLowerCase())
        )
      );
    }
    
    if (filters.languages.length > 0) {
      filtered = filtered.filter(item => 
        item.language.some(lang => 
          filters.languages.some(filterLang => filterLang.toLowerCase() === lang.toLowerCase())
        )
      );
    }
    
    if (filters.years.length > 0) {
      filtered = filtered.filter(item => filters.years.includes(item.year));
    }
    
    if (filters.sources.length > 0) {
      filtered = filtered.filter(item => 
        filters.sources.some(filterSource => 
          filterSource.toLowerCase() === item.source.toLowerCase()
        )
      );
    }

    setPapers(filtered);
  }, [allPapers]);

  const handleSearch = useCallback((filteredData: FuzzingItem[]) => {
    setPapers(filteredData);
  }, []);

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <div>
            <h1 className="text-3xl font-bold text-gray-900 mb-2">Research Papers</h1>
            <p className="text-gray-600 mb-6">
              Collection of high-quality fuzzing research papers from top-tier conferences and journals
            </p>
          </div>
          
          <div className="flex justify-between items-center mb-4">
            <SearchBar 
              data={allPapers} 
              onFilter={handleSearch}
              filters={currentFilters}
            />
          </div>
          
          <p className="text-sm text-gray-500 mb-6">
            Showing {papers.length} of {allPapers.length} papers
          </p>
        </div>

        <TagSelector 
          onFiltersChange={applyFilters}
          fuzzingData={allPapers}
        />

        <div className="grid gap-6">
          {papers.map((paper) => (
            <div key={paper.id} className="bg-white rounded-lg shadow-md p-6">
              <div className="flex justify-between items-start mb-4">
                <h2 className="text-xl font-semibold text-gray-900">{paper.name}</h2>
                <span className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm">
                  {paper.source}
                </span>
              </div>
              
              <p className="text-gray-600 mb-4">{paper.description}</p>
              
              <div className="flex flex-wrap gap-2 mb-4">
                {paper.category.map((cat) => (
                  <span key={cat} className="px-2 py-1 bg-gray-100 text-gray-700 rounded text-sm">
                    {cat}
                  </span>
                ))}
              </div>
              
              <div className="flex items-center justify-between">
                <div className="text-sm text-gray-500">
                  <span>Year: {paper.year}</span>
                  <span className="mx-2">•</span>
                  <span>Languages: {paper.language.join(", ")}</span>
                </div>
                <a
                  href={paper.link}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="text-blue-600 hover:text-blue-800 font-medium"
                >
                  View Paper →
                </a>
              </div>
            </div>
          ))}
        </div>
      </div>
    </main>
  );
}