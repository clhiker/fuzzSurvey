export default function Home() {
  return (
    <main className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
      <div className="container mx-auto px-4 py-8">
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Fuzzing Survey
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            A comprehensive collection of fuzzing research papers and tools
            for researchers, developers, and security enthusiasts
          </p>
        </div>
        
        <div className="grid md:grid-cols-2 gap-8 mb-12">
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">Research Papers</h2>
            <p className="text-gray-600 mb-4">
              Curated collection of high-quality fuzzing papers from top-tier conferences and journals
            </p>
            <ul className="space-y-2 text-gray-600">
              <li>• CCF B class and above publications</li>
              <li>• Comprehensive categorization and tagging</li>
              <li>• Abstracts and links to original sources</li>
            </ul>
          </div>
          
          <div className="bg-white rounded-lg shadow-md p-6">
            <h2 className="text-2xl font-semibold text-gray-900 mb-4">Open Source Tools</h2>
            <p className="text-gray-600 mb-4">
              Collection of widely used open-source fuzzing tools with detailed information
            </p>
            <ul className="space-y-2 text-gray-600">
              <li>• Popular tools from the security community</li>
              <li>• GitHub links and documentation</li>
              <li>• Technical features and use cases</li>
            </ul>
          </div>
        </div>
        
        <div className="text-center">
          <div className="bg-white rounded-lg shadow-md p-8">
            <h3 className="text-xl font-semibold text-gray-900 mb-4">Explore by Category</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div className="bg-gray-50 rounded-lg p-4">
                <h4 className="font-medium text-gray-900">Mutation-based</h4>
                <p className="text-sm text-gray-600"> AFL, Honggfuzz</p>
              </div>
              <div className="bg-gray-50 rounded-lg p-4">
                <h4 className="font-medium text-gray-900">Generation-based</h4>
                <p className="text-sm text-gray-600"> LibFuzzer, JQF</p>
              </div>
              <div className="bg-gray-50 rounded-lg p-4">
                <h4 className="font-medium text-gray-900">Hybrid</h4>
                <p className="text-sm text-gray-600"> Angora, EcoFuzz</p>
              </div>
              <div className="bg-gray-50 rounded-lg p-4">
                <h4 className="font-medium text-gray-900">Symbolic Execution</h4>
                <p className="text-sm text-gray-600"> KLEE, S2E</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  );
}