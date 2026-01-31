"""LLM Gateway service for abstracting LLM providers."""
from openai import AsyncOpenAI
from typing import Optional, Dict, List
import structlog
import tiktoken
import redis.asyncio as redis
import json

from config import settings

logger = structlog.get_logger()


class LLMGateway:
    """Gateway for LLM API calls with caching and cost tracking."""
    
    def __init__(self):
        self.openai_client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.redis_client: Optional[redis.Redis] = None
        self.encoding = tiktoken.encoding_for_model("gpt-4")
    
    async def _get_redis(self) -> Optional[redis.Redis]:
        """Get Redis client (lazy initialization)."""
        if self.redis_client is None:
            try:
                self.redis_client = await redis.from_url(
                    settings.redis_url,
                    decode_responses=True
                )
            except Exception as e:
                logger.warning("Redis connection failed, caching disabled", error=str(e))
        return self.redis_client
    
    def _count_tokens(self, text: str) -> int:
        """Count tokens in text."""
        return len(self.encoding.encode(text))
    
    def _calculate_cost(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        """Calculate cost based on model and token usage."""
        # Pricing as of 2024 (approximate)
        pricing = {
            "gpt-4-turbo-preview": {"prompt": 0.01 / 1000, "completion": 0.03 / 1000},
            "gpt-4": {"prompt": 0.03 / 1000, "completion": 0.06 / 1000},
            "gpt-3.5-turbo": {"prompt": 0.0005 / 1000, "completion": 0.0015 / 1000},
        }
        
        model_pricing = pricing.get(model, pricing["gpt-4-turbo-preview"])
        return (prompt_tokens * model_pricing["prompt"]) + (completion_tokens * model_pricing["completion"])
    
    async def _get_cache_key(self, prompt: str, model: str) -> str:
        """Generate cache key for prompt."""
        import hashlib
        prompt_hash = hashlib.sha256(prompt.encode()).hexdigest()
        return f"llm:cache:{model}:{prompt_hash}"
    
    async def complete(
        self,
        prompt: str,
        model: str = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        use_cache: bool = True,
    ) -> Dict:
        """Complete a prompt using LLM."""
        model = model or settings.openai_model
        
        # Check cache
        if use_cache:
            redis_client = await self._get_redis()
            if redis_client:
                cache_key = await self._get_cache_key(prompt, model)
                cached = await redis_client.get(cache_key)
                if cached:
                    logger.debug("Cache hit", model=model)
                    return json.loads(cached)
        
        # Count tokens
        prompt_tokens = self._count_tokens(prompt)
        
        try:
            # Call OpenAI API
            response = await self.openai_client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are an expert code reviewer and software architect."},
                    {"role": "user", "content": prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens,
            )
            
            content = response.choices[0].message.content
            completion_tokens = response.usage.completion_tokens
            total_tokens = response.usage.total_tokens
            
            # Calculate cost
            cost = self._calculate_cost(model, prompt_tokens, completion_tokens)
            
            result = {
                "content": content,
                "tokens_used": total_tokens,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "model": model,
                "cost": cost,
            }
            
            # Cache result
            if use_cache and redis_client:
                cache_key = await self._get_cache_key(prompt, model)
                await redis_client.setex(
                    cache_key,
                    settings.redis_cache_ttl,
                    json.dumps(result)
                )
            
            logger.info(
                "LLM completion",
                model=model,
                tokens=total_tokens,
                cost=f"${cost:.4f}"
            )
            
            return result
        
        except Exception as e:
            logger.error("LLM API error", model=model, error=str(e))
            raise
    
    async def close(self):
        """Close connections."""
        if self.redis_client:
            await self.redis_client.close()
