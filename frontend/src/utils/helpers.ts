import { Severity, Category } from '../types';

/**
 * Get severity color for UI
 */
export function getSeverityColor(severity: string): string {
  switch (severity) {
    case Severity.CRITICAL:
      return 'text-red-600 bg-red-50';
    case Severity.HIGH:
      return 'text-orange-600 bg-orange-50';
    case Severity.MEDIUM:
      return 'text-yellow-600 bg-yellow-50';
    case Severity.LOW:
      return 'text-blue-600 bg-blue-50';
    case Severity.INFO:
      return 'text-gray-600 bg-gray-50';
    default:
      return 'text-gray-600 bg-gray-50';
  }
}

/**
 * Get severity badge background
 */
export function getSeverityBadgeClass(severity: string): string {
  switch (severity) {
    case Severity.CRITICAL:
      return 'bg-red-100 text-red-800';
    case Severity.HIGH:
      return 'bg-orange-100 text-orange-800';
    case Severity.MEDIUM:
      return 'bg-yellow-100 text-yellow-800';
    case Severity.LOW:
      return 'bg-blue-100 text-blue-800';
    case Severity.INFO:
      return 'bg-gray-100 text-gray-800';
    default:
      return 'bg-gray-100 text-gray-800';
  }
}

/**
 * Get category color
 */
export function getCategoryColor(category: string): string {
  switch (category) {
    case Category.SECURITY:
      return 'text-red-600';
    case Category.QUALITY:
      return 'text-blue-600';
    case Category.STYLE:
      return 'text-purple-600';
    case Category.PERFORMANCE:
      return 'text-green-600';
    case Category.DOCUMENTATION:
      return 'text-indigo-600';
    case Category.BUG:
      return 'text-red-600';
    default:
      return 'text-gray-600';
  }
}

/**
 * Format date to readable string
 */
export function formatDate(date: string | Date): string {
  const d = new Date(date);
  return d.toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

/**
 * Get API error message
 */
export function getErrorMessage(error: any): string {
  if (!error) return 'An unknown error occurred';
  
  if (error.response?.data?.detail) {
    return error.response.data.detail;
  }
  
  if (error.response?.data?.message) {
    return error.response.data.message;
  }
  
  if (error.message) {
    return error.message;
  }
  
  return 'An unknown error occurred';
}

/**
 * Highlight code syntax (simple version)
 */
export function highlightCode(code: string, language: string): string {
  // This is a placeholder - in production, use Highlight.js or similar
  return code;
}

/**
 * Copy text to clipboard
 */
export async function copyToClipboard(text: string): Promise<boolean> {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    return false;
  }
}

/**
 * Get language display name
 */
export function getLanguageDisplayName(lang: string): string {
  const names: Record<string, string> = {
    python: 'Python',
    javascript: 'JavaScript',
    typescript: 'TypeScript',
    java: 'Java',
    cpp: 'C++',
    csharp: 'C#',
    go: 'Go',
    rust: 'Rust',
  };
  return names[lang.toLowerCase()] || lang;
}

/**
 * Get supported languages
 */
export const SUPPORTED_LANGUAGES = ['python', 'javascript', 'typescript'];
