"""Static analysis service."""
import subprocess
import json
import tempfile
import os
from typing import List, Dict, Optional
from pathlib import Path
import structlog

from app.models.finding import Finding, Severity, Category

logger = structlog.get_logger()


class StaticAnalyzer:
    """Service for running static analysis tools."""
    
    def __init__(self):
        self.supported_languages = {
            "python": ["pylint", "bandit"],
            "javascript": ["eslint"],
            "typescript": ["eslint"],
        }
    
    def _detect_language(self, file_path: str) -> Optional[str]:
        """Detect programming language from file extension."""
        ext = Path(file_path).suffix.lower()
        language_map = {
            ".py": "python",
            ".js": "javascript",
            ".jsx": "javascript",
            ".ts": "typescript",
            ".tsx": "typescript",
        }
        return language_map.get(ext)
    
    def _run_pylint(self, file_path: str, content: str) -> List[Dict]:
        """Run Pylint on Python code."""
        findings = []
        
        try:
            # Write content to temporary file
            with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
                f.write(content)
                temp_path = f.name
            
            try:
                # Run pylint
                result = subprocess.run(
                    ["pylint", "--output-format=json", temp_path],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                
                if result.returncode == 0:
                    return findings  # No issues
                
                # Parse JSON output
                try:
                    pylint_output = json.loads(result.stdout)
                    for issue in pylint_output:
                        # Map Pylint severity to our severity
                        pylint_severity = issue.get("type", "").upper()
                        severity_map = {
                            "ERROR": Severity.HIGH,
                            "WARNING": Severity.MEDIUM,
                            "CONVENTION": Severity.LOW,
                            "REFACTOR": Severity.LOW,
                            "INFO": Severity.INFO,
                        }
                        
                        findings.append({
                            "severity": severity_map.get(pylint_severity, Severity.MEDIUM),
                            "category": Category.QUALITY,
                            "rule": issue.get("message-id", "unknown"),
                            "message": issue.get("message", ""),
                            "line": issue.get("line", 0),
                            "column": issue.get("column", 0),
                            "tool": "pylint",
                        })
                except json.JSONDecodeError:
                    logger.warning("Failed to parse Pylint JSON output", file_path=file_path)
            
            finally:
                os.unlink(temp_path)
        
        except subprocess.TimeoutExpired:
            logger.warning("Pylint timeout", file_path=file_path)
        except Exception as e:
            logger.error("Pylint error", file_path=file_path, error=str(e))
        
        return findings
    
    def _run_bandit(self, file_path: str, content: str) -> List[Dict]:
        """Run Bandit security scanner on Python code."""
        findings = []
        
        try:
            # Write content to temporary file
            with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
                f.write(content)
                temp_path = f.name
            
            try:
                # Run bandit
                result = subprocess.run(
                    ["bandit", "-f", "json", temp_path],
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                
                # Bandit returns 1 if issues found, 0 if clean
                if result.returncode not in [0, 1]:
                    return findings
                
                try:
                    bandit_output = json.loads(result.stdout)
                    for issue in bandit_output.get("results", []):
                        # Map Bandit severity
                        bandit_severity = issue.get("issue_severity", "").upper()
                        severity_map = {
                            "HIGH": Severity.HIGH,
                            "MEDIUM": Severity.MEDIUM,
                            "LOW": Severity.LOW,
                        }
                        
                        findings.append({
                            "severity": severity_map.get(bandit_severity, Severity.MEDIUM),
                            "category": Category.SECURITY,
                            "rule": issue.get("test_id", "unknown"),
                            "message": issue.get("issue_text", ""),
                            "line": issue.get("line_number", 0),
                            "column": None,
                            "tool": "bandit",
                            "fix_suggestion": issue.get("issue_cwe", {}).get("link"),
                        })
                except json.JSONDecodeError:
                    logger.warning("Failed to parse Bandit JSON output", file_path=file_path)
            
            finally:
                os.unlink(temp_path)
        
        except subprocess.TimeoutExpired:
            logger.warning("Bandit timeout", file_path=file_path)
        except Exception as e:
            logger.error("Bandit error", file_path=file_path, error=str(e))
        
        return findings
    
    async def analyze_file(self, file_path: str, content: str) -> Dict:
        """Analyze a single file and return findings."""
        language = self._detect_language(file_path)
        
        if not language:
            logger.info("Unsupported language", file_path=file_path)
            return {
                "file_path": file_path,
                "language": None,
                "findings": [],
                "metrics": {},
                "summary": "Language not supported",
            }
        
        all_findings = []
        tools = self.supported_languages.get(language, [])
        
        # Run language-specific tools
        if "pylint" in tools:
            pylint_findings = self._run_pylint(file_path, content)
            all_findings.extend(pylint_findings)
        
        if "bandit" in tools and language == "python":
            bandit_findings = self._run_bandit(file_path, content)
            all_findings.extend(bandit_findings)
        
        # Calculate metrics
        metrics = {
            "total_findings": len(all_findings),
            "by_severity": {
                "critical": sum(1 for f in all_findings if f["severity"] == Severity.CRITICAL),
                "high": sum(1 for f in all_findings if f["severity"] == Severity.HIGH),
                "medium": sum(1 for f in all_findings if f["severity"] == Severity.MEDIUM),
                "low": sum(1 for f in all_findings if f["severity"] == Severity.LOW),
            },
            "by_category": {
                cat.value: sum(1 for f in all_findings if f["category"] == cat)
                for cat in Category
            },
        }
        
        summary = f"Found {len(all_findings)} issues: {metrics['by_severity']['high']} high, {metrics['by_severity']['medium']} medium"
        
        return {
            "file_path": file_path,
            "language": language,
            "findings": all_findings,
            "metrics": metrics,
            "summary": summary,
        }
