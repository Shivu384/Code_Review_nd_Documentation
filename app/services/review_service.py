"""Review service - orchestrates the review process."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import structlog

from app.core.database import get_db
from app.models.pr_review import PRReview, ReviewStatus
from app.models.analysis_report import AnalysisReport
from app.models.finding import Finding
from app.models.review_comment import ReviewComment, CommentSide
from app.services.static_analyzer import StaticAnalyzer
from app.services.reviewer_agent import ReviewerAgent
from app.services.github_service import GitHubService

logger = structlog.get_logger()


class ReviewService:
    """Service for orchestrating PR reviews."""
    
    def __init__(self):
        self.static_analyzer = StaticAnalyzer()
        self.reviewer_agent = ReviewerAgent()
        self.github_service = GitHubService()
    
    async def queue_review(self, pr_review_id: str):
        """Queue a review task (async processing)."""
        # In a real implementation, this would use Celery or similar
        # For now, we'll process synchronously
        await self.process_review(pr_review_id)
    
    async def process_review(self, pr_review_id: str):
        """Process a PR review."""
        from app.core.database import AsyncSessionLocal
        
        async with AsyncSessionLocal() as db:
            # Get PR review
            result = await db.execute(
                select(PRReview).where(PRReview.id == pr_review_id)
            )
            pr_review = result.scalar_one_or_none()
            
            if not pr_review:
                logger.error("PR review not found", pr_review_id=pr_review_id)
                return
            
            # Update status
            pr_review.status = ReviewStatus.PROCESSING
            await db.commit()
            
            logger.info(
                "Starting review",
                pr_review_id=pr_review_id,
                pr_id=pr_review.pr_id,
                files_count=len(pr_review.files_changed)
            )
            
            try:
                # Parse diff to get changed code
                changed_files = self._parse_diff(pr_review.diff)
                
                # Process each changed file
                all_comments = []
                for file_path, file_content in changed_files.items():
                    if not file_content:  # Skip deleted files
                        continue
                    
                    # Run static analysis
                    analysis_result = await self.static_analyzer.analyze_file(
                        file_path,
                        file_content
                    )
                    
                    # Save analysis report
                    analysis_report = AnalysisReport(
                        pr_review_id=pr_review.id,
                        file_path=file_path,
                        language=analysis_result["language"] or "unknown",
                        findings=[],
                        metrics=analysis_result["metrics"],
                        summary=analysis_result["summary"],
                    )
                    db.add(analysis_report)
                    await db.flush()
                    
                    # Save findings
                    findings = []
                    for finding_data in analysis_result["findings"]:
                        finding = Finding(
                            analysis_report_id=analysis_report.id,
                            severity=finding_data["severity"],
                            category=finding_data["category"],
                            rule=finding_data["rule"],
                            message=finding_data["message"],
                            file_path=file_path,
                            line=finding_data["line"],
                            column=finding_data.get("column"),
                            fix_suggestion=finding_data.get("fix_suggestion"),
                            tool=finding_data["tool"],
                        )
                        db.add(finding)
                        findings.append(finding_data)
                    
                    await db.flush()
                    
                    # Run reviewer agent
                    review_result = await self.reviewer_agent.review_file(
                        file_path=file_path,
                        code_content=file_content,
                        findings=findings,
                    )
                    
                    # Create review comments
                    for comment_data in review_result["comments"]:
                        comment = ReviewComment(
                            pr_review_id=pr_review.id,
                            file_path=comment_data["file_path"],
                            line=comment_data["line"],
                            side=CommentSide(comment_data["side"]),
                            severity=comment_data["severity"],
                            category=comment_data["category"],
                            body=comment_data["body"],
                            suggestion=comment_data.get("suggestion"),
                            posted=False,
                        )
                        db.add(comment)
                        all_comments.append(comment)
                    
                    await db.flush()
                
                # Post comments to GitHub
                posted_count = 0
                for comment in all_comments[:50]:  # Limit to 50 comments per PR
                    try:
                        github_comment_id = await self.github_service.post_pr_comment(
                            repo_full_name=pr_review.repo_id,
                            pr_number=pr_review.pr_id,
                            file_path=comment.file_path,
                            line=comment.line,
                            body=comment.body,
                            side=comment.side.value,
                            suggestion=comment.suggestion,
                        )
                        comment.posted = True
                        comment.github_comment_id = github_comment_id
                        posted_count += 1
                    except Exception as e:
                        logger.error(
                            "Failed to post comment",
                            comment_id=str(comment.id),
                            error=str(e)
                        )
                
                # Update status
                pr_review.status = ReviewStatus.COMPLETED
                await db.commit()
                
                logger.info(
                    "Review completed",
                    pr_review_id=pr_review_id,
                    comments_posted=posted_count,
                    total_comments=len(all_comments)
                )
            
            except Exception as e:
                logger.error("Review failed", pr_review_id=pr_review_id, error=str(e))
                pr_review.status = ReviewStatus.FAILED
                await db.commit()
                raise
    
    def _parse_diff(self, diff: str) -> dict:
        """Parse unified diff to extract changed file contents."""
        files = {}
        current_file = None
        current_content = []
        in_hunk = False
        
        for line in diff.split("\n"):
            if line.startswith("+++ b/"):
                # Save previous file
                if current_file and current_content:
                    files[current_file] = "\n".join(current_content)
                
                # Start new file
                current_file = line[6:].strip()  # Remove "+++ b/"
                current_content = []
                in_hunk = False
            
            elif line.startswith("@@"):
                in_hunk = True
            
            elif in_hunk:
                if line.startswith("+") and not line.startswith("++"):
                    # Added line
                    current_content.append(line[1:])
                elif not line.startswith("-"):
                    # Context line (keep for context)
                    if line.startswith(" "):
                        current_content.append(line[1:])
        
        # Save last file
        if current_file and current_content:
            files[current_file] = "\n".join(current_content)
        
        return files
