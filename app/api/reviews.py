"""Review API endpoints."""
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
import structlog

from app.core.database import get_db
from app.models.pr_review import PRReview
from app.models.review_comment import ReviewComment
from app.models.finding import Finding
from app.models.analysis_report import AnalysisReport
from app.services.static_analyzer import StaticAnalyzer
from app.services.reviewer_agent import ReviewerAgent
from app.services.llm_gateway import LLMGateway

logger = structlog.get_logger()
router = APIRouter()

# --- Request/Response models for paste-based (inline) endpoints ---


class AnalyzeRequest(BaseModel):
    """Request body for paste-based code review."""
    code: str = Field(..., min_length=1, description="Source code to analyze")
    language: str = Field(..., description="Language identifier: python, javascript, typescript")
    filename: Optional[str] = Field(None, description="Optional filename for context (e.g. main.py)")


class DocumentRequest(BaseModel):
    """Request body for documentation generation."""
    code: str = Field(..., min_length=1, description="Source code to document")
    language: str = Field(..., description="Language identifier")


@router.get("/reviews")
async def list_reviews(
    db: AsyncSession = Depends(get_db),
    limit: int = 50,
    offset: int = 0,
):
    """List all PR reviews."""
    result = await db.execute(
        select(PRReview)
        .order_by(PRReview.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    reviews = result.scalars().all()
    
    # Get counts for each review
    reviews_data = []
    for review in reviews:
        # Get findings summary
        findings_result = await db.execute(
            select(Finding)
            .join(AnalysisReport)
            .where(AnalysisReport.pr_review_id == review.id)
        )
        findings = findings_result.scalars().all()
        
        findings_summary = {
            "critical": sum(1 for f in findings if f.severity == "critical"),
            "high": sum(1 for f in findings if f.severity == "high"),
            "medium": sum(1 for f in findings if f.severity == "medium"),
            "low": sum(1 for f in findings if f.severity == "low"),
            "info": sum(1 for f in findings if f.severity == "info"),
        }
        
        # Get comments count
        comments_result = await db.execute(
            select(ReviewComment).where(ReviewComment.pr_review_id == review.id)
        )
        comments_count = len(comments_result.scalars().all())
        
        reviews_data.append({
            "review_id": str(review.id),
            "pr_id": review.pr_id,
            "repo_id": review.repo_id,
            "status": review.status.value,
            "comments_count": comments_count,
            "findings_summary": findings_summary,
            "created_at": review.created_at.isoformat(),
            "updated_at": review.updated_at.isoformat(),
        })
    
    # Get total count
    count_result = await db.execute(select(PRReview))
    total = len(count_result.scalars().all())
    
    return {
        "reviews": reviews_data,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get("/reviews/{review_id}")
async def get_review(
    review_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get review status and results."""
    result = await db.execute(
        select(PRReview).where(PRReview.id == review_id)
    )
    review = result.scalar_one_or_none()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    # Get findings summary
    findings_result = await db.execute(
        select(Finding)
        .join(AnalysisReport)
        .where(AnalysisReport.pr_review_id == review.id)
    )
    findings = findings_result.scalars().all()
    
    findings_summary = {
        "critical": sum(1 for f in findings if f.severity == "critical"),
        "high": sum(1 for f in findings if f.severity == "high"),
        "medium": sum(1 for f in findings if f.severity == "medium"),
        "low": sum(1 for f in findings if f.severity == "low"),
        "info": sum(1 for f in findings if f.severity == "info"),
    }
    
    # Get comments count
    comments_result = await db.execute(
        select(ReviewComment).where(ReviewComment.pr_review_id == review.id)
    )
    comments_count = len(comments_result.scalars().all())
    
    return {
        "review_id": str(review.id),
        "pr_id": review.pr_id,
        "repo_id": review.repo_id,
        "status": review.status.value,
        "comments_count": comments_count,
        "findings_summary": findings_summary,
        "created_at": review.created_at.isoformat(),
        "updated_at": review.updated_at.isoformat(),
    }


@router.get("/reviews/{review_id}/comments")
async def get_review_comments(
    review_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get review comments."""
    # Verify review exists
    result = await db.execute(
        select(PRReview).where(PRReview.id == review_id)
    )
    review = result.scalar_one_or_none()
    
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
    
    # Get comments
    comments_result = await db.execute(
        select(ReviewComment)
        .where(ReviewComment.pr_review_id == review.id)
        .order_by(ReviewComment.severity, ReviewComment.line)
    )
    comments = comments_result.scalars().all()
    
    return {
        "comments": [
            {
                "id": str(c.id),
                "file_path": c.file_path,
                "line": c.line,
                "side": c.side.value,
                "severity": c.severity.value,
                "category": c.category.value,
                "body": c.body,
                "suggestion": c.suggestion,
                "posted": c.posted,
            }
            for c in comments
        ]
    }


def _filename_for_language(language: str) -> str:
    """Return a default filename for the given language (for static analysis)."""
    m = {"python": "main.py", "javascript": "main.js", "typescript": "main.ts"}
    return m.get(language.lower(), "main.txt")


@router.post("/analyze")
async def analyze_code(req: AnalyzeRequest):
    """
    Run code review on pasted code (no DB persistence).
    Uses StaticAnalyzer + ReviewerAgent; returns findings and suggestions.
    """
    filename = req.filename or _filename_for_language(req.language)
    static_analyzer = StaticAnalyzer()
    reviewer_agent = ReviewerAgent()
    try:
        analysis_result = await static_analyzer.analyze_file(filename, req.code)
        findings = analysis_result.get("findings", [])
        # Pass findings as-is (StaticAnalyzer returns Severity/Category enums)
        review_result = await reviewer_agent.review_file(
            file_path=filename,
            code_content=req.code,
            findings=findings,
        )
        comments = review_result.get("comments", [])
        # Normalize comment severity/category to strings for JSON
        comments_out = []
        for c in comments:
            comments_out.append({
                "file_path": c.get("file_path", filename),
                "line": c.get("line", 0),
                "side": c.get("side", "RIGHT") if not hasattr(c.get("side"), "value") else c["side"].value,
                "severity": _enum_val(c.get("severity")),
                "category": _enum_val(c.get("category")),
                "body": c.get("body", ""),
                "suggestion": c.get("suggestion"),
            })
        def _enum_val(v):
            return v.value if hasattr(v, "value") else v

        return {
            "language": analysis_result.get("language") or req.language,
            "findings": [
                {
                    "severity": _enum_val(f.get("severity")),
                    "category": _enum_val(f.get("category")),
                    "rule": f.get("rule"),
                    "message": f.get("message"),
                    "file_path": filename,
                    "line": f.get("line"),
                    "column": f.get("column"),
                    "fix_suggestion": f.get("fix_suggestion"),
                    "tool": f.get("tool"),
                }
                for f in findings
            ],
            "metrics": analysis_result.get("metrics", {}),
            "summary": analysis_result.get("summary", ""),
            "comments": comments_out,
            "review_summary": review_result.get("review_summary", ""),
        }
    except Exception as e:
        logger.exception("Analyze failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/document")
async def generate_documentation(req: DocumentRequest):
    """
    Generate documentation for pasted code using LLM.
    Returns markdown content; no DB persistence.
    """
    llm = LLMGateway()
    prompt = f"""Generate clear, concise documentation for the following {req.language} code.

Include:
1. Purpose / overview
2. Main components (functions, classes, exports)
3. Parameters and return values where relevant
4. Usage notes or examples if helpful

Format the output in Markdown. Do not include the code itself unless illustrating usage.

Code:
```
{req.code}
```
"""
    try:
        result = await llm.complete(
            prompt=prompt,
            temperature=0.3,
            max_tokens=2000,
        )
        return {"content": result["content"]}
    except Exception as e:
        logger.exception("Document generation failed", error=str(e))
        raise HTTPException(status_code=500, detail=f"Documentation generation failed: {str(e)}")
