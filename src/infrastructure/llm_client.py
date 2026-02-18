from openai import AsyncClient, APIConnectionError, APITimeoutError
from src.core.config import settings
import json
import asyncio
import logging

# Configure logger
logger = logging.getLogger(__name__)

class OllamaClient:
    def __init__(self):
        # Ensure base_url ends with /v1
        base_url = settings.OLLAMA_BASE_URL
        if not base_url.endswith("/v1") and not base_url.endswith("/v1/"):
            if base_url.endswith("/"):
                base_url += "v1"
            else:
                base_url += "/v1"
        
        self.client = AsyncClient(
            base_url=base_url,
            api_key="ollama"  # Required but ignored by Ollama
        )
        self.model = settings.OLLAMA_MODEL

    async def generate_json(self, prompt: str) -> dict:
        """
        Generates a JSON response from the Ollama model with retry logic.
        """
        messages = [
            {"role": "user", "content": prompt}
        ]
        
        max_retries = 3
        base_delay = 1

        for attempt in range(max_retries):
            try:
                response = await self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    response_format={"type": "json_object"},
                    timeout=settings.OLLAMA_TIMEOUT
                )
                
                content = response.choices[0].message.content
                if not content:
                    raise ValueError("Empty response from Ollama")

                return json.loads(content)

            except (APIConnectionError, APITimeoutError) as e:
                logger.warning(f"Attempt {attempt + 1}/{max_retries} failed: {str(e)}")
                if attempt == max_retries - 1:
                    raise e
                await asyncio.sleep(base_delay * (2 ** attempt))  # Exponential backoff
            
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse JSON response: {content}")
                raise e
            
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                raise e

ollama_client = OllamaClient()
