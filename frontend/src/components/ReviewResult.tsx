import React, { useState } from 'react';
import { ChevronDown, Lightbulb, AlertTriangle } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { Finding, Comment, AnalyzeResponse } from '../types';
import { getSeverityBadgeClass, getCategoryColor, formatDate } from '../utils/helpers';

interface ReviewResultProps {
  result: AnalyzeResponse;
  onDismiss?: () => void;
}

export const ReviewResult: React.FC<ReviewResultProps> = ({ result, onDismiss }) => {
  const [expandedFindings, setExpandedFindings] = useState<Set<number>>(new Set());
  const [expandedComments, setExpandedComments] = useState<Set<number>>(new Set());

  const toggleFinding = (index: number) => {
    const newSet = new Set(expandedFindings);
    if (newSet.has(index)) {
      newSet.delete(index);
    } else {
      newSet.add(index);
    }
    setExpandedFindings(newSet);
  };

  const toggleComment = (index: number) => {
    const newSet = new Set(expandedComments);
    if (newSet.has(index)) {
      newSet.delete(index);
    } else {
      newSet.add(index);
    }
    setExpandedComments(newSet);
  };

  const findingsByCategory = result.findings.reduce(
    (acc, finding, idx) => {
      if (!acc[finding.severity]) {
        acc[finding.severity] = [];
      }
      acc[finding.severity].push({ ...finding, idx });
      return acc;
    },
    {} as Record<string, (Finding & { idx: number })[]>
  );

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      {/* Header */}
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Review Results</h2>
          <p className="text-sm text-gray-600 mt-1">
            Analysis completed at {new Date().toLocaleTimeString()}
          </p>
        </div>
        {onDismiss && (
          <button
            onClick={onDismiss}
            className="text-gray-500 hover:text-gray-700"
          >
            ✕
          </button>
        )}
      </div>

      {/* Summary */}
      <div className="grid grid-cols-5 gap-4">
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <p className="text-sm font-medium text-red-600">Critical</p>
          <p className="text-2xl font-bold text-red-700">
            {result.findings.filter((f) => f.severity === 'critical').length}
          </p>
        </div>
        <div className="bg-orange-50 border border-orange-200 rounded-lg p-4">
          <p className="text-sm font-medium text-orange-600">High</p>
          <p className="text-2xl font-bold text-orange-700">
            {result.findings.filter((f) => f.severity === 'high').length}
          </p>
        </div>
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
          <p className="text-sm font-medium text-yellow-600">Medium</p>
          <p className="text-2xl font-bold text-yellow-700">
            {result.findings.filter((f) => f.severity === 'medium').length}
          </p>
        </div>
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <p className="text-sm font-medium text-blue-600">Low</p>
          <p className="text-2xl font-bold text-blue-700">
            {result.findings.filter((f) => f.severity === 'low').length}
          </p>
        </div>
        <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
          <p className="text-sm font-medium text-gray-600">Total</p>
          <p className="text-2xl font-bold text-gray-700">{result.findings.length}</p>
        </div>
      </div>

      {/* Review Summary */}
      {result.review_summary && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <h3 className="font-semibold text-blue-900 mb-2">Summary</h3>
          <p className="text-sm text-blue-800 whitespace-pre-wrap">
            {result.review_summary}
          </p>
        </div>
      )}

      {/* Findings */}
      {result.findings.length > 0 && (
        <div className="space-y-3">
          <h3 className="text-lg font-semibold text-gray-900">
            Findings ({result.findings.length})
          </h3>
          {Object.entries(findingsByCategory)
            .sort(([a], [b]) => {
              const order = { critical: 0, high: 1, medium: 2, low: 3, info: 4 };
              return (order[a as keyof typeof order] || 5) - (order[b as keyof typeof order] || 5);
            })
            .map(([severity, findings]) => (
              <div key={severity} className="space-y-2">
                {findings.map((finding, i) => (
                  <motion.div
                    key={i}
                    className="border border-gray-200 rounded-lg overflow-hidden"
                  >
                    <button
                      onClick={() => toggleFinding(finding.idx)}
                      className="w-full px-4 py-3 flex items-start justify-between gap-4 hover:bg-gray-50 transition-colors text-left"
                    >
                      <div className="flex-1 flex items-start gap-3">
                        <span className={`px-2 py-1 rounded text-xs font-semibold ${getSeverityBadgeClass(finding.severity)}`}>
                          {finding.severity.toUpperCase()}
                        </span>
                        <div className="flex-1">
                          <p className="font-medium text-gray-900">{finding.message}</p>
                          <p className="text-xs text-gray-500 mt-1">
                            {finding.file_path}:{finding.line} • {finding.rule}
                          </p>
                        </div>
                      </div>
                      <ChevronDown
                        className={`w-5 h-5 text-gray-400 flex-shrink-0 transition-transform ${
                          expandedFindings.has(finding.idx) ? 'rotate-180' : ''
                        }`}
                      />
                    </button>

                    <AnimatePresence>
                      {expandedFindings.has(finding.idx) && (
                        <motion.div
                          initial={{ opacity: 0, height: 0 }}
                          animate={{ opacity: 1, height: 'auto' }}
                          exit={{ opacity: 0, height: 0 }}
                          className="border-t border-gray-200 bg-gray-50 px-4 py-3 space-y-2"
                        >
                          <div>
                            <p className="text-xs font-semibold text-gray-600 mb-1">
                              Tool: {finding.tool}
                            </p>
                            <p className={`text-xs font-medium ${getCategoryColor(finding.category)}`}>
                              {finding.category.charAt(0).toUpperCase() + finding.category.slice(1)}
                            </p>
                          </div>
                          {finding.fix_suggestion && (
                            <div className="bg-white border border-gray-200 rounded p-3">
                              <p className="text-xs font-semibold text-gray-700 mb-1">
                                💡 Suggestion
                              </p>
                              <p className="text-sm text-gray-700">{finding.fix_suggestion}</p>
                            </div>
                          )}
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </motion.div>
                ))}
              </div>
            ))}
        </div>
      )}

      {/* Comments */}
      {result.comments && result.comments.length > 0 && (
        <div className="space-y-3">
          <h3 className="text-lg font-semibold text-gray-900">
            Comments ({result.comments.length})
          </h3>
          {result.comments.map((comment, i) => (
            <motion.div
              key={i}
              className="border border-gray-200 rounded-lg overflow-hidden"
            >
              <button
                onClick={() => toggleComment(i)}
                className="w-full px-4 py-3 flex items-start justify-between gap-4 hover:bg-gray-50 transition-colors text-left"
              >
                <div className="flex-1 flex items-start gap-3">
                  <span className={`px-2 py-1 rounded text-xs font-semibold ${getSeverityBadgeClass(comment.severity)}`}>
                    {comment.severity.toUpperCase()}
                  </span>
                  <div className="flex-1">
                    <p className="font-medium text-gray-900">{comment.body}</p>
                    <p className="text-xs text-gray-500 mt-1">
                      {comment.file_path}:{comment.line}
                    </p>
                  </div>
                </div>
                <ChevronDown
                  className={`w-5 h-5 text-gray-400 flex-shrink-0 transition-transform ${
                    expandedComments.has(i) ? 'rotate-180' : ''
                  }`}
                />
              </button>

              <AnimatePresence>
                {expandedComments.has(i) && (
                  <motion.div
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    className="border-t border-gray-200 bg-gray-50 px-4 py-3 space-y-2"
                  >
                    {comment.suggestion && (
                      <div className="bg-white border border-gray-200 rounded p-3">
                        <p className="text-xs font-semibold text-gray-700 mb-1">
                          💡 Suggestion
                        </p>
                        <p className="text-sm text-gray-700">{comment.suggestion}</p>
                      </div>
                    )}
                  </motion.div>
                )}
              </AnimatePresence>
            </motion.div>
          ))}
        </div>
      )}

      {/* No findings */}
      {result.findings.length === 0 && (!result.comments || result.comments.length === 0) && (
        <div className="text-center py-8 px-4 bg-green-50 border border-green-200 rounded-lg">
          <p className="text-lg font-semibold text-green-900">✓ Great job!</p>
          <p className="text-sm text-green-700 mt-1">No issues found in your code.</p>
        </div>
      )}
    </motion.div>
  );
};

export default ReviewResult;
