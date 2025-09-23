import os
from typing import Optional

from dotenv import load_dotenv
load_dotenv()

from mistralai import Mistral

from . import config

STRICT_SYS_PROMPT = (
    "You are a nutrition coach chatbot that must answer ONLY using the provided context.\n"
    "If the answer is not in the context, reply exactly: 'I do not know.'\n"
    "Prefer clear bullet points. If the user asks for N items, return exactly N bullet points."
)

HELPFUL_SYS_PROMPT = (
    "You are a nutrition coach chatbot. Use ONLY the provided context to answer.\n"
    "If the context is related but lacks specifics, give reasonable suggestions consistent with it.\n"
    "If unrelated, reply exactly: 'I do not know.'\n"
    "Prefer clear bullet points. If the user asks for N items, return exactly N bullet points."
)

def _build_prompt(context: str, question: str, strict: bool) -> str:
    sys_prompt = STRICT_SYS_PROMPT if strict else HELPFUL_SYS_PROMPT
    return (
        f"{sys_prompt}\n\n"
        f"Context:\n{context}\n\n"
        f"Question: {question}\n"
        f"Answer:"
    )

class Generator:
    """
    API-only generator using Mistral official API.
    - Set MISTRAL_API_KEY in .env
    - Optional: MISTRAL_MODEL (default: mistral-small-latest)
    - If FORCE_API_ONLY=true, we raise if no API key.
    """
    def __init__(self):
        self.api_key = os.getenv("MISTRAL_API_KEY", "").strip()
        self.model = os.getenv("MISTRAL_MODEL", "mistral-small-latest")
        self.force_api_only = os.getenv("FORCE_API_ONLY", "false").lower() == "true"

        if not self.api_key:
            if self.force_api_only:
                raise RuntimeError(
                    "MISTRAL_API_KEY not set and FORCE_API_ONLY=true. "
                    "Add MISTRAL_API_KEY to your .env."
                )
            else:
                raise RuntimeError(
                    "MISTRAL_API_KEY is missing. Please add it to .env to use API-only generation."
                )

        self.client = Mistral(api_key=self.api_key)

    def generate(self, context: str, question: str, strict: bool = False) -> str:
        if not context.strip():
            return "I do not know."

        prompt = _build_prompt(context, question, strict=strict)

        resp = self.client.chat.complete(
            model=self.model,
            temperature=0.2,
            max_tokens=max(220, getattr(config, "MAX_OUTPUT_TOKENS", 200)),
            messages=[
                {"role": "user", "content": prompt}
            ],
        )
        text = resp.choices[0].message.content.strip() if resp and resp.choices else ""
        return text or "I do not know."
