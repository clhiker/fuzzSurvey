export interface FuzzingItem {
  id: string;
  name: string;
  type: "Paper" | "Tool";
  source: string;
  year: number;
  link: string;
  category: string[];
  domain: string[];
  technique: string[];
  language: string[];
  openSource: boolean;
  description: string;
  doi?: string;
}

export interface FilterOptions {
  types: ("Paper" | "Tool")[];
  categories: string[];
  domains: string[];
  techniques: string[];
  languages: string[];
  years: number[];
  sources: string[];
}

export interface SearchFilters {
  query: string;
  filters: FilterOptions;
}