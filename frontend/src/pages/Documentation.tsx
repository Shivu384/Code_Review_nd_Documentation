import React, { useState } from 'react';
import { motion } from 'framer-motion';
import CodeEditor from '../components/CodeEditor';
import Loader from '../components/Loader';
import ErrorState from '../components/ErrorState';
import DocumentationResult from '../components/DocumentationResult';
import { useGenerateDocumentation } from '../hooks/useApi';

export const Documentation: React.FC = () => {
  const [code, setCode] = useState('');
  const [language, setLanguage] = useState('python');
  const { data: result, loading, error, execute: generateDocs } = useGenerateDocumentation();

  const handleGenerate = async () => {
    if (!code.trim()) {
      alert('Please paste some code first');
      return;
    }

    await generateDocs({
      code,
      language,
    });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 rounded-2xl shadow-lg p-6 text-white">
        <h1 className="text-3xl font-bold">
          Documentation Generator
        </h1>
        <p className="mt-2 text-white/90">
          Automatically generate clear, professional documentation from your code
        </p>
      </div>

      {/* Main content */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left: Editor */}
        <motion.div
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.3 }}
          className="space-y-4"
        >
          <CodeEditor
            value={code}
            onChange={setCode}
            language={language}
            onLanguageChange={setLanguage}
            height="500px"
            showLanguageSelector
            placeholder="Paste your code here..."
          />

          <button
            onClick={handleGenerate}
            disabled={loading || !code.trim()}
            className="w-full px-6 py-4 bg-gradient-to-r from-green-500 via-emerald-600 to-teal-600 text-white font-bold text-lg rounded-xl hover:shadow-2xl hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100 transition-all duration-300"
          >
            {loading ? 'Generating...' : '📝 Generate Documentation'}
          </button>
        </motion.div>

        {/* Right: Results */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.3, delay: 0.1 }}
          className="space-y-4"
        >
          {loading && <Loader message="Generating documentation..." size="lg" />}

          {error && !loading && (
            <ErrorState error={error} onRetry={() => handleGenerate()} />
          )}

          {result && !loading && !error && (
            <DocumentationResult
              content={result.content}
              language={language}
              onDismiss={() => {
                // Keep result visible, just allow clearing code
              }}
            />
          )}

          {!loading && !error && !result && (
            <div className="flex items-center justify-center h-64 border-2 border-dashed border-gray-300 rounded-lg text-gray-500">
              <p className="text-center">
                <span className="block text-lg font-medium mb-1">Documentation will appear here</span>
                <span className="text-sm">Paste code and click generate to get started</span>
              </p>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  );
};

export default Documentation;
