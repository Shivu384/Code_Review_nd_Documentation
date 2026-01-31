import { useState, useCallback } from 'react';
import { AxiosError } from 'axios';
import { apiClient } from '../services/api';
import {
  AnalyzeRequest,
  AnalyzeResponse,
  DocumentRequest,
  DocumentResponse,
  ReviewListResponse,
  ReviewDetailsResponse,
} from '../types';

export interface UseAsyncState<T> {
  data: T | null;
  loading: boolean;
  error: AxiosError | null;
  execute: (...args: any[]) => Promise<T | null>;
}

/**
 * Generic async hook for API calls
 */
export function useAsync<T, A extends any[]>(
  asyncFunction: (...args: A) => Promise<T>,
  immediate: boolean = false
): UseAsyncState<T> {
  const [data, setData] = useState<T | null>(null);
  const [loading, setLoading] = useState<boolean>(immediate);
  const [error, setError] = useState<AxiosError | null>(null);

  const execute = useCallback(
    async (...args: A) => {
      setLoading(true);
      setError(null);
      try {
        const result = await asyncFunction(...args);
        setData(result);
        return result;
      } catch (err) {
        const axiosError = err as AxiosError;
        setError(axiosError);
        return null;
      } finally {
        setLoading(false);
      }
    },
    [asyncFunction]
  );

  return { data, loading, error, execute };
}

/**
 * Hook for code analysis
 */
export function useAnalyzeCode() {
  return useAsync<AnalyzeResponse, [AnalyzeRequest]>(
    (request) => apiClient.analyzeCode(request),
    false
  );
}

/**
 * Hook for documentation generation
 */
export function useGenerateDocumentation() {
  return useAsync<DocumentResponse, [DocumentRequest]>(
    (request) => apiClient.generateDocumentation(request),
    false
  );
}

/**
 * Hook for listing reviews
 */
export function useListReviews() {
  return useAsync<ReviewListResponse, [number, number]>(
    (limit, offset) => apiClient.listReviews(limit, offset),
    false
  );
}

/**
 * Hook for getting review details
 */
export function useGetReviewDetails() {
  return useAsync<ReviewDetailsResponse, [string]>(
    (reviewId) => apiClient.getReviewDetails(reviewId),
    false
  );
}

/**
 * Hook for getting review comments
 */
export function useGetReviewComments() {
  return useAsync<any, [string]>(
    (reviewId) => apiClient.getReviewComments(reviewId),
    false
  );
}

/**
 * Hook for health check
 */
export function useHealthCheck() {
  return useAsync<any, []>(
    () => apiClient.healthCheck(),
    false
  );
}
