import logging
from typing import Optional
from openai import OpenAI
from src.common.settings import settings
from src.infrastructure.llm.prompt import SQL_GEN_SYSTEM_PROMPT

logger = logging.getLogger(__name__)

class LLMClient:
    def __init__(self, base_url: Optional[str] = None, model: Optional[str] = None):
        self.base_url = base_url or settings.ollama_base_url
        self.model = model or settings.ollama_model
        self.client = OpenAI(base_url=self.base_url, api_key="nokeyneeded")

    def generate_sql(self, question: str, schema_ddl: str, default_limit: int) -> str:
        system = SQL_GEN_SYSTEM_PROMPT.format(schema=schema_ddl, default_limit=default_limit).strip()
        resp = self.client.chat.completions.create(
            model=self.model,
            temperature=0,
            n=1,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": question},
            ],
        )
        content = resp.choices[0].message.content or ""
        raw = content.strip()
        # Log the raw model output for debugging
        logger.debug(f"LLM raw content: {raw!r}")

        # Remove code fences if present
        cleaned = raw.replace("```sql", "").replace("```", "").strip()

        # Extract after SQLQuery: if present
        if cleaned.lower().startswith("sqlquery:"):
            cleaned = cleaned[len("SQLQuery:"):].strip()

        # Collapse whitespace
        cleaned = " ".join(cleaned.split())

        # Keep only the first SQL statement (up to the first semicolon).
        # If no semicolon, keep the whole string (validator will check it).
        semi = cleaned.find(";")
        if semi != -1:
            cleaned = cleaned[: semi + 1]

        logger.debug(f"LLM extracted SQL: {cleaned!r}")
        return cleaned
