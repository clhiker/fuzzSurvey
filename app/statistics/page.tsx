import { FuzzingItem } from "@/types";
import { fuzzingData } from "@/data/fuzzingData";

export default function StatisticsPage() {
  const papers = fuzzingData.filter(item => item.type === "Paper");
  const tools = fuzzingData.filter(item => item.type === "Tool");

  const yearStats = fuzzingData.reduce((acc, item) => {
    acc[item.year] = (acc[item.year] || 0) + 1;
    return acc;
  }, {} as Record<number, number>);

  const categoryStats = fuzzingData.reduce((acc, item) => {
    item.category.forEach(cat => {
      acc[cat] = (acc[cat] || 0) + 1;
    });
    return acc;
  }, {} as Record<string, number>);

  const domainStats = fuzzingData.reduce((acc, item) => {
    item.domain.forEach(dom => {
      acc[dom] = (acc[dom] || 0) + 1;
    });
    return acc;
  }, {} as Record<string, number>);

  const sortedYears = Object.entries(yearStats).sort(([a], [b]) => parseInt(a) - parseInt(b));
  const sortedCategories = Object.entries(categoryStats).sort(([,a], [,b]) => b - a);
  const sortedDomains = Object.entries(domainStats).sort(([,a], [,b]) => b - a);

  return (
    <main className="min-h-screen bg-gray-50">
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-4">Statistics</h1>
          <p className="text-gray-600">
            Overview of the fuzzing papers and tools collection
          </p>
        </div>

        <div className="grid md:grid-cols-2 gap-8 mb-8">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Overview</h2>
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-gray-600">Total Papers</span>
                <span className="text-2xl font-bold text-blue-600">{papers.length}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-600">Total Tools</span>
                <span className="text-2xl font-bold text-green-600">{tools.length}</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-gray-600">Total Items</span>
                <span className="text-2xl font-bold text-gray-900">{fuzzingData.length}</span>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Distribution by Year</h2>
            <div className="space-y-3">
              {sortedYears.map(([year, count]) => (
                <div key={year} className="flex items-center">
                  <span className="text-gray-600 w-16">{year}</span>
                  <div className="flex-1 bg-gray-200 rounded-full h-6 ml-4">
                    <div
                      className="bg-blue-600 h-6 rounded-full flex items-center justify-end pr-2"
                      style={{ width: `${(count / Math.max(...Object.values(yearStats))) * 100}%` }}
                    >
                      <span className="text-white text-sm font-medium">{count}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="grid md:grid-cols-2 gap-8">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Categories</h2>
            <div className="space-y-3">
              {sortedCategories.map(([category, count]) => (
                <div key={category} className="flex items-center">
                  <span className="text-gray-600 w-32">{category}</span>
                  <div className="flex-1 bg-gray-200 rounded-full h-6 ml-4">
                    <div
                      className="bg-green-600 h-6 rounded-full flex items-center justify-end pr-2"
                      style={{ width: `${(count / Math.max(...Object.values(categoryStats))) * 100}%` }}
                    >
                      <span className="text-white text-sm font-medium">{count}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">Domains</h2>
            <div className="space-y-3">
              {sortedDomains.map(([domain, count]) => (
                <div key={domain} className="flex items-center">
                  <span className="text-gray-600 w-32">{domain}</span>
                  <div className="flex-1 bg-gray-200 rounded-full h-6 ml-4">
                    <div
                      className="bg-purple-600 h-6 rounded-full flex items-center justify-end pr-2"
                      style={{ width: `${(count / Math.max(...Object.values(domainStats))) * 100}%` }}
                    >
                      <span className="text-white text-sm font-medium">{count}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}