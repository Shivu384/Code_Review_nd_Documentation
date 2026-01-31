import React, { useState } from 'react';
import { motion } from 'framer-motion';
import CodeEditor from '../components/CodeEditor';
import Loader from '../components/Loader';
import ErrorState from '../components/ErrorState';
import ReviewResult from '../components/ReviewResult';
import { useAnalyzeCode } from '../hooks/useApi';
import { SUPPORTED_LANGUAGES } from '../utils/helpers';

export const CodeReview: React.FC = () => {
  const [code, setCode] = useState('');
  const [language, setLanguage] = useState('python');
  const { data: result, loading, error, execute: analyzeCode } = useAnalyzeCode();

  const handleAnalyze = async () => {
    if (!code.trim()) {
      alert('Please paste some code first');
      return;
    }

    await analyzeCode({
      code,
      language,
      filename: `main.${language === 'typescript' ? 'ts' : language === 'javascript' ? 'js' : 'py'}`,
    });
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 via-teal-500 to-cyan-400 rounded-2xl shadow-lg p-6 text-white">
        <h1 className="text-3xl font-bold">
          Code Review
        </h1>
        <p className="mt-2 text-white/90">
          Paste your code and get instant AI-powered analysis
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
            onClick={handleAnalyze}
            disabled={loading || !code.trim()}
            className="w-full px-6 py-4 bg-gradient-to-r from-blue-600 via-teal-500 to-cyan-400 text-white font-bold text-lg rounded-xl hover:shadow-2xl hover:scale-105 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:scale-100 transition-all duration-300"
          >
            {loading ? 'Analyzing...' : '🚀 Run Code Review'}
          </button>
        </motion.div>

        {/* Right: Results */}
        <motion.div
          initial={{ opacity: 0, x: 20 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ duration: 0.3, delay: 0.1 }}
          className="space-y-4"
        >
          {loading && <Loader message="Analyzing your code..." size="lg" />}

          {error && !loading && (
            <ErrorState error={error} onRetry={() => handleAnalyze()} />
          )}

          {result && !loading && !error && (
            <ReviewResult
              result={result}
              onDismiss={() => {
                // Clear result but keep the code
              }}
            />
          )}

          {!loading && !error && !result && (
            <div className="flex items-center justify-center h-64 border-2 border-dashed border-purple-300 rounded-2xl text-gray-500 bg-white">
              <p className="text-center">
                <span className="block text-lg font-semibold mb-2 text-purple-600">✨ Results will appear here</span>
                <span className="text-sm text-gray-600">Paste code and run analysis to get started</span>
              </p>
            </div>
          )}
        </motion.div>
      </div>
    </div>
  );
};

export default CodeReview;
