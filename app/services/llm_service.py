# Groq LLM integration
# Handles all communication with the Groq API

import time

from groq import Groq

from app.config import settings
from app.core.logging import logger

client = Groq(api_key=settings.groq_api_key)


def chat_completion(
    messages: list[dict],
    max_tokens: int = 512,
    temperature: float = 0.7,
) -> str:
    """
    Send a list of messages to Groq and return the response text.
    messages format: [{"role": "system"|"user"|"assistant", "content": "..."}]
    """
    last_error = None
    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=settings.groq_model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=temperature,
                timeout=60,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            last_error = e
            logger.warning(f"Groq API attempt {attempt + 1} failed: {e}")
            if attempt < 1:
                time.sleep(1)

    logger.error(f"Groq API failed after 2 attempts: {last_error}")
    raise last_error
