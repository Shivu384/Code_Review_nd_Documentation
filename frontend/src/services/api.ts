import axios, { AxiosInstance, AxiosError } from 'axios';
import {
  AnalyzeRequest,
  AnalyzeResponse,
  DocumentRequest,
  DocumentResponse,
  ReviewListResponse,
  ReviewDetailsResponse,
} from '../types';

// API base URL from environment or default
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

class APIClient {
  private axiosInstance: AxiosInstance;

  constructor() {
    this.axiosInstance = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Add response interceptor for error handling
    this.axiosInstance.interceptors.response.use(
      (response) => response,
      (error) => {
        // Log error for debugging
        console.error('API Error:', error.response?.data || error.message);
        throw error;
      }
    );
  }

  /**
   * Analyze code using POST /api/v1/analyze
   */
  async analyzeCode(request: AnalyzeRequest): Promise<AnalyzeResponse> {
    const { data } = await this.axiosInstance.post<AnalyzeResponse>(
      '/api/v1/analyze',
      request
    );
    return data;
  }

  /**
   * Generate documentation using POST /api/v1/document
   */
  async generateDocumentation(request: DocumentRequest): Promise<DocumentResponse> {
    const { data } = await this.axiosInstance.post<DocumentResponse>(
      '/api/v1/document',
      request
    );
    return data;
  }

  /**
   * List reviews using GET /api/v1/reviews
   */
  async listReviews(limit: number = 50, offset: number = 0): Promise<ReviewListResponse> {
    const { data } = await this.axiosInstance.get<ReviewListResponse>(
      '/api/v1/reviews',
      {
        params: { limit, offset },
      }
    );
    return data;
  }

  /**
   * Get review details using GET /api/v1/reviews/{review_id}
   */
  async getReviewDetails(reviewId: string): Promise<ReviewDetailsResponse> {
    const { data } = await this.axiosInstance.get<ReviewDetailsResponse>(
      `/api/v1/reviews/${reviewId}`
    );
    return data;
  }

  /**
   * Get review comments using GET /api/v1/reviews/{review_id}/comments
   */
  async getReviewComments(reviewId: string) {
    const { data } = await this.axiosInstance.get(
      `/api/v1/reviews/${reviewId}/comments`
    );
    return data;
  }

  /**
   * Health check
   */
  async healthCheck(): Promise<any> {
    const { data } = await this.axiosInstance.get('/health');
    return data;
  }

  /**
   * Get API version info
   */
  async getApiInfo(): Promise<any> {
    const { data } = await this.axiosInstance.get('/');
    return data;
  }

  /**
   * Get API base URL
   */
  getBaseURL(): string {
    return API_BASE_URL;
  }
}

// Export singleton instance
export const apiClient = new APIClient();

// Export for testing/override
export default APIClient;
