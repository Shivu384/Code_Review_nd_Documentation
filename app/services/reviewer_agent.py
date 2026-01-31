"""Reviewer Agent - Single agent for code review."""
from typing import List, Dict
import structlog

from app.services.llm_gateway import LLMGateway
from app.models.finding import Finding, Severity, Category

logger = structlog.get_logger()


class ReviewerAgent:
    """Single agent that performs code review using static analysis + LLM."""
    
    def __init__(self):
        self.llm_gateway = LLMGateway()
    
    def _create_review_prompt(
        self,
        file_path: str,
        code_content: str,
        findings: List[Dict],
        context: str = "",
    ) -> str:
        """Create prompt for LLM-based code review."""
        findings_text = "\n".join([
            f"- Line {f['line']}: [{f['severity'].value.upper()}] {f['category'].value}: {f['message']} ({f['tool']})"
            for f in findings
        ])
        
        prompt = f"""You are an expert code reviewer. Review the following code file and provide actionable feedback.

File: {file_path}

Code:
```python
{code_content}
```

Static Analysis Findings:
{findings_text if findings_text else "No static analysis findings."}

Context:
{context if context else "No additional context provided."}

Please provide:
1. A brief summary of the code quality
2. Prioritized feedback (focus on critical and high-severity issues first)
3. Specific, actionable suggestions for improvement
4. Security concerns if any
5. Best practices recommendations

Format your response as markdown. Be concise but thorough. Focus on issues that matter most for code quality and security.
"""
        return prompt
    
    async def review_file(
        self,
        file_path: str,
        code_content: str,
        findings: List[Dict],
        context: str = "",
    ) -> Dict:
        """Review a single file and generate review comments."""
        logger.info("Reviewing file", file_path=file_path, findings_count=len(findings))
        
        # Create prompt
        prompt = self._create_review_prompt(file_path, code_content, findings, context)
        
        # Get LLM response
        try:
            llm_response = await self.llm_gateway.complete(
                prompt=prompt,
                temperature=0.3,  # Lower temperature for more consistent reviews
                max_tokens=2000,
            )
            
            review_content = llm_response["content"]
            
            # Generate review comments from LLM response and findings
            comments = self._extract_comments_from_review(
                review_content,
                findings,
                file_path
            )
            
            return {
                "file_path": file_path,
                "review_summary": review_content,
                "comments": comments,
                "llm_metadata": {
                    "tokens_used": llm_response["tokens_used"],
                    "cost": llm_response["cost"],
                    "model": llm_response["model"],
                }
            }
        
        except Exception as e:
            logger.error("Review agent error", file_path=file_path, error=str(e))
            # Fallback to basic comments from static analysis
            return {
                "file_path": file_path,
                "review_summary": "Review failed, showing static analysis findings only.",
                "comments": self._findings_to_comments(findings, file_path),
                "error": str(e),
            }
    
    def _extract_comments_from_review(
        self,
        review_content: str,
        findings: List[Dict],
        file_path: str,
    ) -> List[Dict]:
        """Extract structured comments from LLM review and findings."""
        comments = []
        
        # First, add comments for high/critical findings
        for finding in findings:
            if finding["severity"] in [Severity.CRITICAL, Severity.HIGH]:
                comments.append({
                    "file_path": file_path,
                    "line": finding["line"],
                    "side": "RIGHT",
                    "severity": finding["severity"],
                    "category": finding["category"],
                    "body": f"**{finding['severity'].value.upper()}**: {finding['message']}\n\n{finding.get('fix_suggestion', '')}",
                    "suggestion": finding.get("fix_suggestion"),
                })
        
        # Add a general review comment if there are issues
        if findings:
            comments.append({
                "file_path": file_path,
                "line": 1,  # Top of file
                "side": "RIGHT",
                "severity": Severity.INFO,
                "category": Category.QUALITY,
                "body": f"## Code Review Summary\n\n{review_content}",
                "suggestion": None,
            })
        
        return comments
    
    def _findings_to_comments(self, findings: List[Dict], file_path: str) -> List[Dict]:
        """Convert findings to review comments (fallback)."""
        return [
            {
                "file_path": file_path,
                "line": f["line"],
                "side": "RIGHT",
                "severity": f["severity"],
                "category": f["category"],
                "body": f"**{f['tool']}**: {f['message']}",
                "suggestion": f.get("fix_suggestion"),
            }
            for f in findings
        ]
