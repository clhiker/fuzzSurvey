"use client";

import { useState } from "react";
import { FilterOptions } from "@/types";
import TagModal from "@/components/TagModal";

interface TagSelectorProps {
  onFiltersChange: (filters: FilterOptions) => void;
  fuzzingData: any[];
}

export default function TagSelector({ onFiltersChange, fuzzingData }: TagSelectorProps) {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [currentFilters, setCurrentFilters] = useState<FilterOptions>({
    types: [],
    categories: [],
    domains: [],
    techniques: [],
    languages: [],
    years: [],
    sources: []
  });

  const handleFiltersChange = (filters: FilterOptions) => {
    setCurrentFilters(filters);
    onFiltersChange(filters);
  };

  const openModal = () => setIsModalOpen(true);
  const closeModal = () => setIsModalOpen(false);

  const hasActiveFilters = Object.values(currentFilters).some(values => values.length > 0);

  const getActiveFiltersCount = () => {
    return Object.values(currentFilters).reduce((count, values) => count + values.length, 0);
  };

  return (
    <>
      {/* 标签选择按钮 */}
      <div className="bg-white rounded-lg shadow-md p-6 mb-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <h2 className="text-lg font-semibold text-gray-900">标签筛选</h2>
            {hasActiveFilters && (
              <span className="px-2 py-1 bg-blue-100 text-blue-800 rounded-full text-xs">
                {getActiveFiltersCount()} 已选
              </span>
            )}
          </div>
          
          <button
            onClick={openModal}
            className="flex items-center gap-2 px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6V4m0 2a2 2 0 100 4m0-4a2 2 0 110 4m-6 8a2 2 0 100-4m0 4a2 2 0 100 4m0-4v2m0-6V4m6 6v10m6-2a2 2 0 100-4m0 4a2 2 0 100 4m0-4v2m0-6V4" />
            </svg>
            选择标签
          </button>
        </div>

        {hasActiveFilters && (
          <div className="mt-4">
            <div className="flex flex-wrap gap-2">
              {Object.entries(currentFilters).map(([category, values]) => 
                (values as (string | number)[]).map((value: string | number) => (
                  <span
                    key={`${category}-${value}`}
                    className="inline-flex items-center gap-1 px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm"
                  >
                    {value}
                    <button
                      onClick={() => {
                        const newFilters = {
                          ...currentFilters,
                          [category]: (currentFilters[category as keyof FilterOptions] as (string | number)[]).filter(v => v !== value)
                        };
                        setCurrentFilters(newFilters);
                        onFiltersChange(newFilters);
                      }}
                      className="hover:text-blue-600"
                    >
                      ×
                    </button>
                  </span>
                ))
              )}
            </div>
          </div>
        )}
      </div>

      {/* 弹出式标签选择窗口 */}
      <TagModal
        isOpen={isModalOpen}
        onClose={closeModal}
        filters={currentFilters}
        onFiltersChange={handleFiltersChange}
        fuzzingData={fuzzingData}
      />
    </>
  );
}