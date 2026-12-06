"""LLM models: the choices offered per agent, presets, API keys and rate limits.

Model strings use CrewAI's "provider/model" form, e.g. "gemini/gemini-flash-latest".
Each agent's default model is the llm set in config/agents.yaml.
"""
import os

# Models offered per agent in the UI: label shown -> CrewAI model string.
# OpenAI has no free text models; prices are USD per 1M tokens (input / output),
# standard tier, from https://developers.openai.com/api/docs/pricing (checked 2026-12-06).
MODEL_CHOICES = [
    ("Gemini Flash (free)", "gemini/gemini-flash-latest"),
    ("Gemini Flash-Lite (free)", "gemini/gemini-flash-lite-latest"),
    ("GPT-5 nano · $0.05/$0.40", "openai/gpt-5-nano"),
    ("GPT-5.4 nano · $0.20/$1.25", "openai/gpt-5.4-nano"),
]
MODEL_LABELS = {value: label for label, value in MODEL_CHOICES}

# API key each provider needs in .env.
PROVIDER_KEYS = {"gemini": "GEMINI_API_KEY", "openai": "OPENAI_API_KEY"}

# Presets for the quick-select buttons, per agent key in agents.yaml.
FREE_PRESET = {
    "engineering_lead": "gemini/gemini-flash-latest",
    "backend_engineer": "gemini/gemini-flash-lite-latest",
    "frontend_engineer": "gemini/gemini-flash-latest",
    "test_engineer": "gemini/gemini-flash-lite-latest",
}
GPT_PRESET = {
    "engineering_lead": "openai/gpt-5-nano",
    "backend_engineer": "openai/gpt-5-nano",
    "frontend_engineer": "openai/gpt-5-nano",
    "test_engineer": "openai/gpt-5-nano",
}

# Gemini free tier: requests per minute shared by all crews running at the same time.
GEMINI_FREE_RPM = 8


def provider(llm) -> str:
    return str(getattr(llm, "model", llm)).split("/", 1)[0]


def short_name(llm) -> str:
    """Model name without the provider prefix: "gemini/gemini-flash-latest" -> "gemini-flash-latest"."""
    return str(getattr(llm, "model", llm)).split("/", 1)[-1]


def model_label(llm) -> str:
    """Friendly label from MODEL_CHOICES for a model, or the model name itself."""
    name = short_name(llm)
    return next((label for value, label in MODEL_LABELS.items() if value.endswith("/" + name)), name)


def missing_keys(models) -> list[str]:
    """API keys from PROVIDER_KEYS that the given models need but the environment does not have."""
    return sorted({
        PROVIDER_KEYS[p]
        for llm in models
        if (p := provider(llm)) in PROVIDER_KEYS and not os.environ.get(PROVIDER_KEYS[p], "").strip()
    })


def rpm_limit(models, parallel_crews: int = 1) -> int | None:
    """Per-crew request limit: the Gemini free-tier budget split between crews running at once; None if no Gemini model."""
    if any(provider(llm) == "gemini" for llm in models):
        return max(1, GEMINI_FREE_RPM // parallel_crews)
    return None
