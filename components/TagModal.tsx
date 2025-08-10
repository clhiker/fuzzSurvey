"use client";

import { FilterOptions } from "@/types";

interface TagModalProps {
  isOpen: boolean;
  onClose: () => void;
  filters: FilterOptions;
  onFiltersChange: (filters: FilterOptions) => void;
  fuzzingData: any[];
}

export default function TagModal({ isOpen, onClose, filters, onFiltersChange, fuzzingData }: TagModalProps) {
  if (!isOpen) return null;

  // 从数据中提取所有可用的标签
  const getAllTags = () => {
    const categories = new Set<string>();
    const domains = new Set<string>();
    const techniques = new Set<string>();
    const languages = new Set<string>();
    const years = new Set<number>();
    const sources = new Set<string>();
    const types = new Set<string>();

    fuzzingData.forEach(item => {
      item.category.forEach((cat: string) => categories.add(cat));
      item.domain.forEach((dom: string) => domains.add(dom));
      item.technique.forEach((tech: string) => techniques.add(tech));
      item.language.forEach((lang: string) => languages.add(lang));
      years.add(item.year);
      sources.add(item.source);
      types.add(item.type);
    });

    return {
      categories: Array.from(categories).sort(),
      domains: Array.from(domains).sort(),
      techniques: Array.from(techniques).sort(),
      languages: Array.from(languages).sort(),
      years: Array.from(years).sort((a, b) => b - a),
      sources: Array.from(sources).sort(),
      types: Array.from(types).sort()
    };
  };

  const tags = getAllTags();

  const toggleTag = (category: keyof FilterOptions, value: string | number) => {
    const currentValues = filters[category] as (string | number)[];
    const newValues = currentValues.includes(value)
      ? currentValues.filter(v => v !== value)
      : [...currentValues, value];

    const newFilters = {
      ...filters,
      [category]: newValues
    };

    onFiltersChange(newFilters);
  };

  const clearAllFilters = () => {
    const emptyFilters = {
      types: [],
      categories: [],
      domains: [],
      techniques: [],
      languages: [],
      years: [],
      sources: []
    };
    onFiltersChange(emptyFilters);
  };

  const TagSection = ({ title, category, options }: { 
    title: string; 
    category: keyof FilterOptions; 
    options: string[] | number[] 
  }) => (
    <div className="mb-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-3">{title}</h3>
      <div className="flex flex-wrap gap-2 max-h-32 overflow-y-auto p-2 border rounded-lg">
        {options.map((option) => {
          const isSelected = (filters[category] as (string | number)[]).includes(option);
          return (
            <button
              key={option}
              onClick={() => toggleTag(category, option)}
              className={`px-3 py-1.5 rounded-lg text-sm transition-colors ${
                isSelected
                  ? "bg-blue-600 text-white"
                  : "bg-gray-100 text-gray-700 hover:bg-gray-200"
              }`}
            >
              {option}
            </button>
          );
        })}
      </div>
    </div>
  );

  const hasActiveFilters = Object.values(filters).some(values => values.length > 0);

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center">
      {/* 背景遮罩 */}
      <div 
        className="fixed inset-0 bg-black bg-opacity-50 transition-opacity"
        onClick={onClose}
      />
      
      {/* 弹出窗口 */}
      <div className="relative bg-white rounded-lg shadow-xl max-w-4xl w-full mx-4 max-h-[90vh] overflow-hidden">
        {/* 窗口头部 */}
        <div className="flex justify-between items-center p-6 border-b">
          <h2 className="text-2xl font-bold text-gray-900">标签筛选</h2>
          <div className="flex items-center gap-3">
            {hasActiveFilters && (
              <button
                onClick={clearAllFilters}
                className="px-4 py-2 text-sm text-red-600 hover:text-red-800 transition-colors"
              >
                清除所有筛选
              </button>
            )}
            <button
              onClick={onClose}
              className="text-gray-400 hover:text-gray-600 transition-colors"
            >
              <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        </div>

        {/* 窗口内容 */}
        <div className="p-6 overflow-y-auto max-h-[calc(90vh-200px)]">
          <div className="space-y-4">
            <TagSection
              title="类型 (Type)"
              category="types"
              options={tags.types}
            />
            
            <TagSection
              title="分类 (Category)"
              category="categories"
              options={tags.categories}
            />
            
            <TagSection
              title="领域 (Domain)"
              category="domains"
              options={tags.domains}
            />
            
            <TagSection
              title="技术 (Technique)"
              category="techniques"
              options={tags.techniques}
            />
            
            <TagSection
              title="语言 (Language)"
              category="languages"
              options={tags.languages}
            />
            
            <TagSection
              title="年份 (Year)"
              category="years"
              options={tags.years}
            />
            
            <TagSection
              title="来源 (Source)"
              category="sources"
              options={tags.sources}
            />
          </div>

          {hasActiveFilters && (
            <div className="mt-6 p-4 bg-blue-50 rounded-lg">
              <p className="text-sm text-blue-800">
                已选择筛选条件: {Object.entries(filters)
                  .filter(([_, values]) => values.length > 0)
                  .map(([key, values]) => `${key}: ${values.length}`)
                  .join(', ')}
              </p>
            </div>
          )}
        </div>

        {/* 窗口底部 */}
        <div className="flex justify-end gap-3 p-6 border-t bg-gray-50">
          <button
            onClick={clearAllFilters}
            className="px-4 py-2 text-gray-600 hover:text-gray-800 transition-colors"
          >
            清除筛选
          </button>
          <button
            onClick={onClose}
            className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            应用筛选
          </button>
        </div>
      </div>
    </div>
  );
}