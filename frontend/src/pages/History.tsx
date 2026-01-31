import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { ChevronRight } from 'lucide-react';
import Loader from '../components/Loader';
import ErrorState from '../components/ErrorState';
import { useListReviews, useGetReviewDetails } from '../hooks/useApi';
import { formatDate, getSeverityBadgeClass } from '../utils/helpers';
import { ReviewSummary } from '../types';

export const History: React.FC = () => {
  const [selectedReview, setSelectedReview] = useState<ReviewSummary | null>(null);
  const { data: reviewList, loading: listLoading, error: listError, execute: fetchReviews } = useListReviews();
  const { data: details, loading: detailsLoading, execute: fetchDetails } = useGetReviewDetails();

  // Load reviews on mount
  useEffect(() => {
    fetchReviews(50, 0);
  }, []);

  const handleSelectReview = async (review: ReviewSummary) => {
    setSelectedReview(review);
    await fetchDetails(review.review_id);
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">History</h1>
        <p className="text-gray-600 mt-1">
          View and manage your past code reviews and analyses
        </p>
      </div>

      {/* Main content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left: Review list */}
        <div className="lg:col-span-1 border border-gray-200 rounded-lg bg-white divide-y max-h-96 overflow-y-auto">
          {listLoading && <Loader message="Loading reviews..." size="sm" />}

          {listError && !listLoading && (
            <div className="p-4">
              <ErrorState error={listError} />
            </div>
          )}

          {reviewList && reviewList.reviews.length > 0 && (
            <div>
              {reviewList.reviews.map((review) => (
                <motion.button
                  key={review.review_id}
                  onClick={() => handleSelectReview(review)}
                  whileHover={{ backgroundColor: '#f9fafb' }}
                  className={`w-full text-left px-4 py-3 transition-colors ${
                    selectedReview?.review_id === review.review_id
                      ? 'bg-blue-50 border-l-4 border-blue-600'
                      : 'hover:bg-gray-50'
                  }`}
                >
                  <div className="space-y-1">
                    <p className="font-medium text-gray-900">
                      PR #{review.pr_id}
                    </p>
                    <p className="text-xs text-gray-500">
                      {review.repo_id}
                    </p>
                    <p className="text-xs text-gray-400">
                      {formatDate(review.created_at)}
                    </p>
                  </div>
                  <div className="mt-2 flex items-center justify-between">
                    <span className={`px-2 py-1 rounded text-xs font-semibold ${getSeverityBadgeClass(review.status)}`}>
                      {review.status.toUpperCase()}
                    </span>
                    <ChevronRight className="w-4 h-4 text-gray-400" />
                  </div>
                </motion.button>
              ))}
            </div>
          )}

          {!listLoading && !listError && reviewList?.reviews.length === 0 && (
            <div className="p-4 text-center text-gray-500">
              <p className="text-sm">No reviews found</p>
            </div>
          )}
        </div>

        {/* Right: Review details */}
        <div className="lg:col-span-2">
          {selectedReview ? (
            <motion.div
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className="space-y-6"
            >
              {/* Header */}
              <div className="border-b border-gray-200 pb-4">
                <h2 className="text-2xl font-bold text-gray-900">
                  PR #{selectedReview.pr_id}
                </h2>
                <p className="text-gray-600 mt-1">
                  {selectedReview.repo_id}
                </p>
                <p className="text-sm text-gray-500 mt-2">
                  {formatDate(selectedReview.created_at)}
                </p>
              </div>

              {/* Status */}
              <div>
                <h3 className="text-sm font-semibold text-gray-700 mb-2">Status</h3>
                <span className={`px-3 py-1 rounded text-sm font-semibold ${getSeverityBadgeClass(selectedReview.status)}`}>
                  {selectedReview.status.toUpperCase()}
                </span>
              </div>

              {/* Findings Summary */}
              <div>
                <h3 className="text-sm font-semibold text-gray-700 mb-3">Findings</h3>
                <div className="grid grid-cols-5 gap-2">
                  <div className="bg-red-50 border border-red-200 rounded p-3 text-center">
                    <p className="text-xs font-medium text-red-600">Critical</p>
                    <p className="text-lg font-bold text-red-700">
                      {selectedReview.findings_summary.critical}
                    </p>
                  </div>
                  <div className="bg-orange-50 border border-orange-200 rounded p-3 text-center">
                    <p className="text-xs font-medium text-orange-600">High</p>
                    <p className="text-lg font-bold text-orange-700">
                      {selectedReview.findings_summary.high}
                    </p>
                  </div>
                  <div className="bg-yellow-50 border border-yellow-200 rounded p-3 text-center">
                    <p className="text-xs font-medium text-yellow-600">Medium</p>
                    <p className="text-lg font-bold text-yellow-700">
                      {selectedReview.findings_summary.medium}
                    </p>
                  </div>
                  <div className="bg-blue-50 border border-blue-200 rounded p-3 text-center">
                    <p className="text-xs font-medium text-blue-600">Low</p>
                    <p className="text-lg font-bold text-blue-700">
                      {selectedReview.findings_summary.low}
                    </p>
                  </div>
                  <div className="bg-gray-50 border border-gray-200 rounded p-3 text-center">
                    <p className="text-xs font-medium text-gray-600">Info</p>
                    <p className="text-lg font-bold text-gray-700">
                      {selectedReview.findings_summary.info}
                    </p>
                  </div>
                </div>
              </div>

              {/* Comments */}
              <div>
                <h3 className="text-sm font-semibold text-gray-700 mb-2">Comments</h3>
                <p className="text-2xl font-bold text-gray-900">
                  {selectedReview.comments_count}
                </p>
              </div>

              {/* Metadata */}
              <div className="bg-gray-50 rounded-lg p-4 space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-gray-600">Created:</span>
                  <span className="font-medium text-gray-900">
                    {formatDate(selectedReview.created_at)}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-600">Updated:</span>
                  <span className="font-medium text-gray-900">
                    {formatDate(selectedReview.updated_at)}
                  </span>
                </div>
              </div>

              {detailsLoading && <Loader message="Loading details..." size="sm" />}
            </motion.div>
          ) : (
            <div className="flex items-center justify-center h-96 border-2 border-dashed border-gray-300 rounded-lg text-gray-500">
              <p className="text-center">
                <span className="block text-lg font-medium mb-1">Select a review</span>
                <span className="text-sm">Choose a review from the list to see details</span>
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default History;
