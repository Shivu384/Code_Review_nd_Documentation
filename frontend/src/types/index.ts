/**
 * Type definitions inferred from backend API
 */

// Enums
export enum Severity {
  CRITICAL = 'critical',
  HIGH = 'high',
  MEDIUM = 'medium',
  LOW = 'low',
  INFO = 'info',
}

export enum Category {
  SECURITY = 'security',
  QUALITY = 'quality',
  STYLE = 'style',
  PERFORMANCE = 'performance',
  DOCUMENTATION = 'documentation',
  BUG = 'bug',
}

export enum ReviewStatus {
  PENDING = 'pending',
  PROCESSING = 'processing',
  COMPLETED = 'completed',
  FAILED = 'failed',
}

// API Request/Response Types
export interface AnalyzeRequest {
  code: string;
  language: string;
  filename?: string;
}

export interface DocumentRequest {
  code: string;
  language: string;
}

export interface Finding {
  severity: string;
  category: string;
  rule: string;
  message: string;
  file_path: string;
  line: number;
  column?: number;
  fix_suggestion?: string;
  tool: string;
}

export interface Comment {
  file_path: string;
  line: number;
  side: string;
  severity: string;
  category: string;
  body: string;
  suggestion?: string;
}

export interface AnalyzeResponse {
  language: string;
  findings: Finding[];
  metrics: Record<string, any>;
  summary: string;
  comments: Comment[];
  review_summary: string;
}

export interface DocumentResponse {
  content: string;
}

export interface ReviewComment {
  id: string;
  file_path: string;
  line: number;
  side: string;
  severity: string;
  category: string;
  body: string;
  suggestion?: string;
  posted: boolean;
}

export interface ReviewSummary {
  review_id: string;
  pr_id: string;
  repo_id: string;
  status: string;
  comments_count: number;
  findings_summary: {
    critical: number;
    high: number;
    medium: number;
    low: number;
    info: number;
  };
  created_at: string;
  updated_at: string;
}

export interface ReviewListResponse {
  reviews: ReviewSummary[];
  total: number;
  limit: number;
  offset: number;
}

export interface ReviewDetailsResponse extends ReviewSummary {
  comments?: ReviewComment[];
}

// Internal App State Types
export interface CodeReviewResult {
  language: string;
  findings: Finding[];
  comments: Comment[];
  metrics: Record<string, any>;
  summary: string;
  review_summary: string;
  timestamp: Date;
}

export interface DocumentationResult {
  content: string;
  timestamp: Date;
  language?: string;
}

export interface HistoryItem {
  review_id: string;
  pr_id: string;
  repo_id: string;
  status: string;
  type: 'review' | 'documentation';
  created_at: string;
  findings_summary?: {
    critical: number;
    high: number;
    medium: number;
    low: number;
    info: number;
  };
}
