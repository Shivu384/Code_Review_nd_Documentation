"""GitHub API service."""
import jwt
import time
from datetime import datetime, timedelta
from typing import List, Dict
import structlog
import httpx

from config import settings

logger = structlog.get_logger()


class GitHubService:
    """Service for interacting with GitHub API."""
    
    def __init__(self):
        self._installation_tokens: Dict[str, tuple] = {}  # Cache: {installation_id: (token, expires_at)}
    
    def _get_jwt_token(self) -> str:
        """Generate JWT token for GitHub App authentication."""
        with open(settings.github_app_private_key_path, "r") as key_file:
            private_key = key_file.read()
        
        now = int(time.time())
        payload = {
            "iat": now - 60,  # Issued at time (1 minute ago for clock skew)
            "exp": now + (10 * 60),  # Expires in 10 minutes
            "iss": settings.github_app_id,  # Issuer (App ID)
        }
        
        return jwt.encode(payload, private_key, algorithm="RS256")
    
    async def _get_installation_token(self, repo_full_name: str) -> str:
        """Get installation access token for a repository."""
        # Check cache first
        cache_key = repo_full_name
        if cache_key in self._installation_tokens:
            token, expires_at = self._installation_tokens[cache_key]
            if datetime.now() < expires_at:
                return token
        
        # Generate new token
        jwt_token = self._get_jwt_token()
        owner = repo_full_name.split("/")[0]
        
        async with httpx.AsyncClient() as client:
            # Get installation ID
            response = await client.get(
                f"https://api.github.com/app/installations",
                headers={
                    "Authorization": f"Bearer {jwt_token}",
                    "Accept": "application/vnd.github.v3+json",
                }
            )
            response.raise_for_status()
            installations = response.json()
            
            # Find installation for this owner
            installation_id = None
            for inst in installations:
                if inst["account"]["login"] == owner:
                    installation_id = inst["id"]
                    break
            
            if not installation_id:
                raise ValueError(f"No installation found for {owner}")
            
            # Get installation token
            response = await client.post(
                f"https://api.github.com/app/installations/{installation_id}/access_tokens",
                headers={
                    "Authorization": f"Bearer {jwt_token}",
                    "Accept": "application/vnd.github.v3+json",
                }
            )
            response.raise_for_status()
            token_data = response.json()
            
            token = token_data["token"]
            expires_at = datetime.fromisoformat(token_data["expires_at"].replace("Z", "+00:00"))
            
            # Cache token
            self._installation_tokens[cache_key] = (token, expires_at)
            
            return token
    
    async def get_pr_diff(self, repo_full_name: str, pr_number: str) -> str:
        """Get PR diff."""
        token = await self._get_installation_token(repo_full_name)
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}",
                headers={
                    "Authorization": f"token {token}",
                    "Accept": "application/vnd.github.v3.diff",
                }
            )
            response.raise_for_status()
            return response.text
    
    async def get_pr_files(self, repo_full_name: str, pr_number: str) -> List[str]:
        """Get list of files changed in PR."""
        token = await self._get_installation_token(repo_full_name)
        
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/files",
                headers={
                    "Authorization": f"token {token}",
                    "Accept": "application/vnd.github.v3+json",
                }
            )
            response.raise_for_status()
            files = response.json()
            return [f["filename"] for f in files]
    
    async def post_pr_comment(
        self,
        repo_full_name: str,
        pr_number: str,
        file_path: str,
        line: int,
        body: str,
        side: str = "RIGHT",
        suggestion: str = None,
    ) -> str:
        """Post a review comment to a PR."""
        token = await self._get_installation_token(repo_full_name)
        
        # Get commit SHA for the PR
        async with httpx.AsyncClient() as client:
            pr_response = await client.get(
                f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}",
                headers={
                    "Authorization": f"token {token}",
                    "Accept": "application/vnd.github.v3+json",
                }
            )
            pr_response.raise_for_status()
            pr_data = pr_response.json()
            commit_sha = pr_data["head"]["sha"]
            
            # Create review comment
            comment_data = {
                "body": body,
                "commit_id": commit_sha,
                "path": file_path,
                "line": line,
                "side": side.lower(),
            }
            
            if suggestion:
                comment_data["body"] += f"\n\n```suggestion\n{suggestion}\n```"
            
            response = await client.post(
                f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/comments",
                headers={
                    "Authorization": f"token {token}",
                    "Accept": "application/vnd.github.v3+json",
                },
                json=comment_data,
            )
            response.raise_for_status()
            comment_data = response.json()
            
            logger.info(
                "Posted PR comment",
                repo=repo_full_name,
                pr_number=pr_number,
                comment_id=comment_data["id"]
            )
            
            return str(comment_data["id"])
