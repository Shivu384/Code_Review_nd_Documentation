"""GitHub webhook handlers."""
from fastapi import APIRouter, Request, HTTPException, Header, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import hmac
import hashlib
import json
import structlog

from app.core.database import get_db
from app.services.github_service import GitHubService
from app.services.review_service import ReviewService
from app.models.pr_review import PRReview, ReviewStatus
from config import settings

logger = structlog.get_logger()
router = APIRouter()


def verify_webhook_signature(payload: bytes, signature: str) -> bool:
    """Verify GitHub webhook signature."""
    if not signature.startswith("sha256="):
        return False
    
    expected_signature = hmac.new(
        settings.github_webhook_secret.encode(),
        payload,
        hashlib.sha256
    ).hexdigest()
    
    return hmac.compare_digest(f"sha256={expected_signature}", signature)


@router.post("/pr")
async def handle_pr_webhook(
    request: Request,
    x_github_event: str = Header(...),
    x_hub_signature_256: str = Header(..., alias="X-Hub-Signature-256"),
    db: AsyncSession = Depends(get_db),
):
    """Handle GitHub PR webhook events."""
    # Read raw body for signature verification
    body = await request.body()
    
    # Verify signature
    if not verify_webhook_signature(body, x_hub_signature_256):
        logger.warning("Invalid webhook signature")
        raise HTTPException(status_code=401, detail="Invalid signature")
    
    # Parse JSON payload
    try:
        payload = json.loads(body.decode())
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON payload")
    
    event_type = payload.get("action")
    pr_data = payload.get("pull_request", {})
    
    # Only process opened and synchronize events
    if event_type not in ["opened", "synchronize"]:
        logger.info("Ignoring webhook event", event_type=event_type)
        return {"status": "ignored", "reason": f"Event type {event_type} not processed"}
    
    # Extract PR information
    pr_id = str(pr_data.get("number"))
    repo_full_name = payload.get("repository", {}).get("full_name")
    base_sha = pr_data.get("base", {}).get("sha")
    head_sha = pr_data.get("head", {}).get("sha")
    author = pr_data.get("user", {}).get("login")
    
    if not all([pr_id, repo_full_name, base_sha, head_sha]):
        raise HTTPException(status_code=400, detail="Missing required PR fields")
    
    logger.info(
        "Processing PR webhook",
        pr_id=pr_id,
        repo=repo_full_name,
        event_type=event_type
    )
    
    # Fetch PR diff using GitHub service
    github_service = GitHubService()
    try:
        diff = await github_service.get_pr_diff(repo_full_name, pr_id)
        files_changed = await github_service.get_pr_files(repo_full_name, pr_id)
    except Exception as e:
        logger.error("Failed to fetch PR data", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to fetch PR data")
    
    # Create or update PR review record
    result = await db.execute(
        select(PRReview).where(
            PRReview.pr_id == pr_id,
            PRReview.repo_id == repo_full_name
        )
    )
    existing_review = result.scalar_one_or_none()
    
    if existing_review:
        # Update existing review
        existing_review.head_sha = head_sha
        existing_review.diff = diff
        existing_review.files_changed = files_changed
        existing_review.status = ReviewStatus.PENDING
        existing_review.pr_metadata = payload
        pr_review_id = existing_review.id
    else:
        # Create new review
        new_review = PRReview(
            pr_id=pr_id,
            repo_id=repo_full_name,
            base_sha=base_sha,
            head_sha=head_sha,
            author=author,
            files_changed=files_changed,
            diff=diff,
            status=ReviewStatus.PENDING,
            pr_metadata=payload
        )
        db.add(new_review)
        await db.flush()
        pr_review_id = new_review.id
    
    await db.commit()
    
    # Queue review task (async processing)
    review_service = ReviewService()
    await review_service.queue_review(str(pr_review_id))
    
    logger.info("PR review queued", pr_review_id=str(pr_review_id))
    
    return {
        "status": "queued",
        "pr_review_id": str(pr_review_id),
        "pr_id": pr_id,
        "repo": repo_full_name
    }
