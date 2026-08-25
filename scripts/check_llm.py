"""
Verify the Groq (open-source LLM) API key is present and can reach Groq.

Used locally (reads .env) and in GitHub Actions (reads the GROQ_API_KEY secret).
"""

import sys

import config
from openai import OpenAI


def main() -> int:
    if not config.LLM_API_KEY:
        print(
            "GROQ_API_KEY is not set.\n"
            "  Local: add it to your .env file.\n"
            "  GitHub: Settings → Secrets and variables → Actions → "
            "New repository secret named GROQ_API_KEY.",
            file=sys.stderr,
        )
        return 1

    client = OpenAI(base_url=config.LLM_BASE_URL, api_key=config.LLM_API_KEY)
    response = client.chat.completions.create(
        model=config.LLM_MODEL,
        messages=[{"role": "user", "content": "Reply with the single word: ok"}],
        max_tokens=8,
    )
    text = (response.choices[0].message.content or "").strip()
    print(f"LLM reachable via {config.LLM_BASE_URL}")
    print(f"Model: {config.LLM_MODEL}")
    print(f"Reply: {text}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"LLM check failed: {exc}", file=sys.stderr)
        raise SystemExit(1)
