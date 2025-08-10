"use client";

import { useState } from "react";
import { FuzzingItem, FilterOptions } from "@/types";

interface SearchBarProps {
  data: FuzzingItem[];
  onFilter: (filteredData: FuzzingItem[]) => void;
  filters?: FilterOptions;
}

export default function SearchBar({ data, onFilter, filters }: SearchBarProps) {
  const [query, setQuery] = useState("");

  const handleSearch = (searchQuery: string) => {
    setQuery(searchQuery);
    
    let filtered = data;

    // 首先应用标签过滤
    if (filters) {
      filtered = applyFilters(filtered, filters);
    }

    // 然后应用搜索过滤
    if (searchQuery.trim()) {
      filtered = filtered.filter((item) =>
        item.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
        item.category.some(cat => cat.toLowerCase().includes(searchQuery.toLowerCase())) ||
        item.domain.some(dom => dom.toLowerCase().includes(searchQuery.toLowerCase())) ||
        item.technique.some(tech => tech.toLowerCase().includes(searchQuery.toLowerCase())) ||
        item.source.toLowerCase().includes(searchQuery.toLowerCase())
      );
    }

    onFilter(filtered);
  };

  const applyFilters = (items: FuzzingItem[], filters: FilterOptions): FuzzingItem[] => {
    return items.filter((item) => {
      // 类型过滤
      if (filters.types.length > 0 && !filters.types.includes(item.type)) {
        return false;
      }

      // 分类过滤 (大小写不敏感)
      if (filters.categories.length > 0 && !item.category.some(cat => 
        filters.categories.some(filterCat => filterCat.toLowerCase() === cat.toLowerCase())
      )) {
        return false;
      }

      // 领域过滤 (大小写不敏感)
      if (filters.domains.length > 0 && !item.domain.some(dom => 
        filters.domains.some(filterDom => filterDom.toLowerCase() === dom.toLowerCase())
      )) {
        return false;
      }

      // 技术过滤 (大小写不敏感)
      if (filters.techniques.length > 0 && !item.technique.some(tech => 
        filters.techniques.some(filterTech => filterTech.toLowerCase() === tech.toLowerCase())
      )) {
        return false;
      }

      // 语言过滤 (大小写不敏感)
      if (filters.languages.length > 0 && !item.language.some(lang => 
        filters.languages.some(filterLang => filterLang.toLowerCase() === lang.toLowerCase())
      )) {
        return false;
      }

      // 年份过滤
      if (filters.years.length > 0 && !filters.years.includes(item.year)) {
        return false;
      }

      // 来源过滤 (大小写不敏感)
      if (filters.sources.length > 0 && !filters.sources.some(filterSource => 
        filterSource.toLowerCase() === item.source.toLowerCase()
      )) {
        return false;
      }

      return true;
    });
  };

  return (
    <div className="w-full max-w-md">
      <input
        type="text"
        placeholder="Search papers and tools..."
        className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        value={query}
        onChange={(e) => handleSearch(e.target.value)}
      />
    </div>
  );
}