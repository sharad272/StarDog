"""
Configuration for StarDog connection and database settings
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Always load the project-root .env (next to this file), not the process cwd.
# Changing .env does not trigger uvicorn --reload, so callers can invoke reload_env().
_ENV_PATH = Path(__file__).resolve().parent / ".env"


def reload_env() -> None:
    """Re-read .env into process env and refresh LLM settings."""
    global LLM_BASE_URL, LLM_API_KEY, LLM_MODEL
    load_dotenv(_ENV_PATH, override=True)
    LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.groq.com/openai/v1")
    LLM_API_KEY = (
        os.environ.get("LLM_API_KEY")
        or os.environ.get("GROQ_API_KEY")
        or os.environ.get("XAI_API_KEY", "")
    )
    LLM_MODEL = os.environ.get("LLM_MODEL", "openai/gpt-oss-120b")


reload_env()

# StarDog Server Configuration
STARDOG_ENDPOINT = "https://sd-51059e07.stardog.cloud:5820"
STARDOG_USERNAME = "narendra.nagar@alignedautomation.com"
STARDOG_PASSWORD = "Bri!!iouser20061996"
STARDOG_DB_NAME = "dell_assets_kg"

# File paths
ONTOLOGY_FILE = "ontology/dell_assets.ttl"
DATA_FILE = "data/sample_data.ttl"
QUERIES_DIR = "queries"

# RDF Namespace
NAMESPACE = "http://example.org/dell-assets#"

# Open-source LLM Configuration.
#
# Any OpenAI-compatible endpoint works here - just set the 3 vars below (in .env).
# Default is Groq (https://console.groq.com), which has a genuinely free, no-credit-card
# tier (rate-limited, not credit-limited) for open-weight models.
# Get a free key at https://console.groq.com/keys and put it in a .env file
# (local) or as a GitHub Actions/Codespaces secret named GROQ_API_KEY:
#   GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxx
# Model: openai/gpt-oss-120b (Groq's recommended replacement for the
# deprecated llama-3.3-70b-versatile as of Aug 2026 - see
# https://console.groq.com/docs/deprecations for their current model list,
# since Groq periodically retires/renames models).
#
# To use a different provider instead, set in .env:
#   xAI Grok (https://console.x.ai/ - paid, billed per token):
#     LLM_BASE_URL=https://api.x.ai/v1
#     LLM_API_KEY=xai-xxxxxxxxxxxxxxxxxxxxx
#     LLM_MODEL=grok-4.6
#   Hugging Face Inference Providers (https://router.huggingface.co/v1):
#     LLM_BASE_URL=https://router.huggingface.co/v1
#     LLM_API_KEY=hf_xxxxxxxxxxxxxxxxxxxxx
#     LLM_MODEL=Qwen/Qwen2.5-Coder-32B-Instruct:fastest
# LLM_BASE_URL / LLM_API_KEY / LLM_MODEL are set by reload_env() above.
